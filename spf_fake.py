#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SPF邮件伪造测试工具 - 交互式版本
模拟swaks命令进行SPF邮件伪造测试
"""

import smtplib
import socket
import sys
import argparse
import time
import re
from datetime import datetime
from email.mime.text import MIMEText
from email.utils import formatdate
import random
from urllib.parse import urlparse

try:
    import dns.resolver
except ImportError:
    print("❌ 缺少 dnspython 依赖")
    print("请安装: pip install dnspython")
    sys.exit(1)

def get_mx_records(domain):
    """获取域名的MX记录"""
    try:
        mx_records = dns.resolver.resolve(domain, 'MX')
        mx_list = [(mx.preference, str(mx.exchange).rstrip('.')) for mx in mx_records]
        mx_list.sort()  # 按优先级排序
        return mx_list
    except Exception as e:
        print(f"❌ 获取 {domain} 的MX记录失败: {e}")
        return []

def create_email_message(to_email, from_email, subject="SPF Test", body="SPF test message"):
    """创建邮件消息"""
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg['Date'] = formatdate(localtime=True)
    msg['Message-ID'] = f"<{random.randint(100000, 999999)}.{int(time.time())}@spf-test.local>"
    return msg

def send_spf_test_email(to_email, from_email, subject="SPF Test", body="SPF test message", verbose=True):
    """发送SPF测试邮件"""
    try:
        # 获取收件人域名的MX记录
        to_domain = to_email.split('@')[1]
        mx_records = get_mx_records(to_domain)
        
        if not mx_records:
            print(f"❌ 无法获取 {to_domain} 的MX记录")
            return False
        
        # 使用优先级最高的MX服务器
        mx_server = mx_records[0][1]
        
        if verbose:
            print(f"=== 尝试连接 {mx_server}:25...")
        
        # 设置SMTP调试
        if verbose:
            smtplib.SMTP.debuglevel = 1
        
        # 连接SMTP服务器
        with smtplib.SMTP(mx_server, 25, timeout=30) as server:
            if verbose:
                print(f"=== 已连接到 {mx_server}")
            
            # 尝试STARTTLS
            try:
                server.starttls()
                if verbose:
                    print("=== STARTTLS 成功")
            except Exception:
                if verbose:
                    print("=== STARTTLS 不可用，使用明文连接")
            
            # 创建邮件
            msg = create_email_message(to_email, from_email, subject, body)
            
            # 发送邮件
            server.send_message(msg, from_addr=from_email, to_addrs=[to_email])
            
            if verbose:
                print("=== 连接已关闭")
        
        return True
        
    except Exception as e:
        print(f"❌ 发送邮件失败: {e}")
        return False

def check_spf_record(domain):
    """检查域名的SPF记录"""
    try:
        txt_records = dns.resolver.resolve(domain, 'TXT')
        spf_records = []
        for record in txt_records:
            txt_value = str(record).strip('"')
            if txt_value.startswith('v=spf1'):
                spf_records.append(txt_value)
        return spf_records
    except Exception:
        return []

def analyze_spf_policy(spf_record):
    """分析SPF策略强度"""
    if not spf_record:
        return "无SPF记录"
    
    if '-all' in spf_record:
        return "严格策略 (拒绝未授权邮件)"
    elif '~all' in spf_record:
        return "软拒绝策略 (标记为垃圾邮件)"
    elif '+all' in spf_record:
        return "允许所有策略 (无保护)"
    elif '?all' in spf_record:
        return "中性策略 (不做判断)"
    else:
        return "未知策略"

def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_domain(domain):
    """验证域名格式"""
    pattern = r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, domain) is not None

def extract_domain_from_url(url_or_domain):
    """从URL或域名中提取根域名"""
    # 常见的二级域名后缀列表
    SECOND_LEVEL_DOMAINS = [
        # 中国
        'com.cn', 'net.cn', 'org.cn', 'gov.cn', 'edu.cn', 'ac.cn', 'mil.cn',
        'ah.cn', 'bj.cn', 'cq.cn', 'fj.cn', 'gd.cn', 'gs.cn', 'gz.cn', 'gx.cn',
        'ha.cn', 'hb.cn', 'he.cn', 'hi.cn', 'hk.cn', 'hl.cn', 'hn.cn', 'jl.cn',
        'js.cn', 'jx.cn', 'ln.cn', 'mo.cn', 'nm.cn', 'nx.cn', 'qh.cn', 'sc.cn',
        'sd.cn', 'sh.cn', 'sn.cn', 'sx.cn', 'tj.cn', 'tw.cn', 'xj.cn', 'xz.cn',
        'yn.cn', 'zj.cn',
        # 其他国家/地区
        'co.uk', 'org.uk', 'ac.uk', 'gov.uk',
        'co.jp', 'or.jp', 'ne.jp', 'ac.jp', 'go.jp',
        'com.au', 'net.au', 'org.au', 'edu.au', 'gov.au',
        'co.nz', 'net.nz', 'org.nz', 'ac.nz', 'govt.nz',
        'co.kr', 'or.kr', 'ne.kr', 'ac.kr', 'go.kr',
        'com.tw', 'net.tw', 'org.tw', 'edu.tw', 'gov.tw',
        'com.hk', 'net.hk', 'org.hk', 'edu.hk', 'gov.hk',
        'com.sg', 'net.sg', 'org.sg', 'edu.sg', 'gov.sg',
        'co.in', 'net.in', 'org.in', 'ac.in', 'gov.in',
        'co.za', 'net.za', 'org.za', 'ac.za', 'gov.za',
        'com.br', 'net.br', 'org.br', 'gov.br', 'edu.br',
        'com.mx', 'net.mx', 'org.mx', 'gob.mx', 'edu.mx',
    ]
    
    # 如果是空字符串，返回None
    if not url_or_domain:
        return None
    
    url_or_domain = url_or_domain.strip()
    
    # 如果包含 http:// 或 https://，说明是URL
    if url_or_domain.startswith('http://') or url_or_domain.startswith('https://'):
        try:
            parsed = urlparse(url_or_domain)
            domain = parsed.netloc or parsed.path.split('/')[0]
        except Exception:
            return None
    else:
        domain = url_or_domain
    
    # 移除端口号
    if ':' in domain:
        domain = domain.split(':')[0]
    
    # 移除路径
    if '/' in domain:
        domain = domain.split('/')[0]
    
    # 如果域名为空，返回None
    if not domain:
        return None
    
    # 移除 www. 前缀
    parts = domain.lower().split('.')
    
    # 如果只有一部分（没有点），不是有效域名
    if len(parts) < 2:
        return None
    
    # 如果第一部分是 www，移除它
    if parts[0] == 'www' and len(parts) > 2:
        parts = parts[1:]
    
    # 检查是否有二级域名后缀
    if len(parts) >= 3:
        # 检查最后两部分是否是二级域名后缀
        potential_suffix = '.'.join(parts[-2:])
        if potential_suffix in SECOND_LEVEL_DOMAINS:
            # 保留三部分：主域名 + 二级后缀
            root_domain = '.'.join(parts[-3:])
        else:
            # 保留两部分：主域名 + 顶级域名
            root_domain = '.'.join(parts[-2:])
    else:
        # 只有两部分或更少，直接返回
        root_domain = '.'.join(parts)
    
    return root_domain

def load_domains_from_file(file_path):
    """从文件加载域名列表"""
    domains = []
    domains_set = set()  # 用于去重
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # 支持邮箱格式，提取域名部分
                    if '@' in line:
                        domain = line.split('@')[1]
                    else:
                        # 从URL或域名中提取根域名
                        domain = extract_domain_from_url(line)
                    
                    # 验证并添加域名
                    if domain and validate_domain(domain):
                        # 去重
                        if domain not in domains_set:
                            domains.append(domain)
                            domains_set.add(domain)
                    else:
                        print(f"⚠️  跳过无效域名: {line}")
        
        return domains
    except FileNotFoundError:
        print(f"❌ 文件不存在: {file_path}")
        return []
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")
        return []

def batch_spf_test(to_email, domains, email_body="wow", check_spf_only=False):
    """批量SPF测试"""
    results = {
        'total': len(domains),
        'success': 0,
        'failed': 0,
        'vulnerable': [],
        'protected': [],
        'no_spf': [],
        'errors': []
    }
    
    print(f"\n🚀 开始批量SPF测试...")
    print(f"📊 总计域名: {len(domains)}")
    print(f"📧 收件人: {to_email}")
    print("=" * 60)
    
    for i, domain in enumerate(domains, 1):
        print(f"\n[{i}/{len(domains)}] 🌐 测试域名: {domain}")
        print("-" * 40)
        
        try:
            from_email = f"test@{domain}"
            
            # 检查SPF记录
            spf_records = check_spf_record(domain)
            if spf_records:
                print(f"📋 SPF记录: {spf_records[0]}")
                policy = analyze_spf_policy(spf_records[0])
                print(f"🛡️  策略: {policy}")
                
                if "严格" in policy or "较严格" in policy:
                    results['protected'].append(domain)
                    print("✅ 域名受SPF保护")
                else:
                    results['vulnerable'].append(domain)
                    print("⚠️  SPF配置可能存在问题")
            else:
                results['no_spf'].append(domain)
                print("❌ 无SPF记录 - 完全可伪造!")
            
            # 如果不是仅检查SPF，则发送测试邮件
            if not check_spf_only:
                print("📤 发送测试邮件...")
                success = send_spf_test_email(
                    to_email=to_email,
                    from_email=from_email,
                    subject=f"SPF测试 - {domain}",
                    body=email_body,
                    verbose=False
                )
                
                if success:
                    results['success'] += 1
                    print("✅ 邮件发送成功")
                else:
                    results['failed'] += 1
                    print("❌ 邮件发送失败")
            
            # 添加延迟避免被限制
            if i < len(domains):
                time.sleep(random.uniform(1, 3))
                
        except Exception as e:
            results['errors'].append(f"{domain}: {str(e)}")
            print(f"❌ 测试失败: {e}")
    
    return results

def print_batch_results(results):
    """打印批量测试结果"""
    print("\n" + "=" * 60)
    print("📊 批量测试结果统计")
    print("=" * 60)
    
    print(f"📈 总计域名: {results['total']}")
    if not results.get('check_spf_only', True):
        print(f"✅ 发送成功: {results['success']}")
        print(f"❌ 发送失败: {results['failed']}")
    
    print(f"\n🛡️  SPF保护状态:")
    print(f"   🔒 受保护域名: {len(results['protected'])}")
    print(f"   ⚠️  可能存在问题: {len(results['vulnerable'])}")
    print(f"   ❌ 无SPF记录: {len(results['no_spf'])}")
    
    if results['no_spf']:
        print(f"\n❌ 无SPF记录的域名 (完全可伪造):")
        for domain in results['no_spf']:
            print(f"   • {domain}")
    
    if results['vulnerable']:
        print(f"\n⚠️  SPF配置可能存在问题的域名:")
        for domain in results['vulnerable']:
            print(f"   • {domain}")
    
    if results['protected']:
        print(f"\n✅ 受SPF保护的域名:")
        for domain in results['protected']:
            print(f"   • {domain}")
    
    if results['errors']:
        print(f"\n❌ 测试出错的域名:")
        for error in results['errors']:
            print(f"   • {error}")
    
    print("\n💡 建议:")
    if results['no_spf']:
        print("   • 无SPF记录的域名应立即配置SPF记录")
    if results['vulnerable']:
        print("   • SPF配置存在问题的域名应检查并修复SPF策略")
    print("   • 定期检查和更新SPF记录以确保邮件安全")

def batch_interactive_mode(to_email):
    """批量测试交互式模式"""
    print("\n🚀 批量SPF测试模式")
    print("=" * 40)
    
    # 选择域名来源
    print("\n📋 请选择域名来源:")
    print("   1. 从文件读取 (targets.txt)")
    print("   2. 手动输入域名列表")
    print()
    
    while True:
        source_choice = input("请选择来源 (1/2): ").strip()
        if source_choice in ['1', '2']:
            break
        print("❌ 请输入 1 或 2")
    
    domains = []
    
    if source_choice == '1':
        # 从文件读取
        file_path = input("\n📁 请输入文件路径 (直接回车使用 targets.txt): ").strip()
        if not file_path:
            file_path = "targets.txt"
        
        domains = load_domains_from_file(file_path)
        if not domains:
            print("❌ 未能从文件加载域名，请检查文件路径和格式")
            return
        
        print(f"✅ 成功加载 {len(domains)} 个域名")
        print("📋 域名列表:")
        for i, domain in enumerate(domains, 1):
            print(f"   {i}. {domain}")
    
    else:
        # 手动输入
        print("\n📝 请输入域名列表 (每行一个，输入空行结束):")
        while True:
            input_text = input("域名/URL: ").strip()
            if not input_text:
                break
            
            # 支持邮箱格式
            if '@' in input_text:
                domain = input_text.split('@')[1]
            else:
                # 从URL或域名中提取根域名
                domain = extract_domain_from_url(input_text)
            
            if domain and validate_domain(domain):
                domains.append(domain)
                print(f"✅ 已添加: {domain}")
            else:
                print(f"❌ 无效域名/URL: {input_text}")
        
        if not domains:
            print("❌ 未输入任何有效域名")
            return
    
    # 获取邮件内容
    print()
    email_body = input("📝 请输入邮件内容 (直接回车使用默认 'wow'): ").strip()
    if not email_body:
        email_body = "wow"
    
    # 选择测试类型
    print("\n📋 请选择测试类型:")
    print("   1. 仅检查SPF记录 (推荐)")
    print("   2. 检查SPF记录 + 发送测试邮件")
    print()
    
    while True:
        test_choice = input("请选择类型 (1/2): ").strip()
        if test_choice in ['1', '2']:
            break
        print("❌ 请输入 1 或 2")
    
    check_spf_only = (test_choice == '1')
    
    print(f"\n📋 批量测试配置:")
    print(f"   收件人: {to_email}")
    print(f"   域名数量: {len(domains)}")
    print(f"   邮件内容: {email_body}")
    print(f"   测试类型: {'仅检查SPF' if check_spf_only else 'SPF检查+邮件发送'}")
    print()
    
    # 确认开始测试
    proceed = input("🚀 是否开始批量测试? (Y/n): ").strip().lower()
    if proceed in ['n', 'no', '否']:
        print("❌ 测试已取消")
        return
    
    # 执行批量测试
    results = batch_spf_test(to_email, domains, email_body, check_spf_only)
    
    # 显示结果
    print_batch_results(results)

def interactive_mode():
    """交互式模式"""
    print("=" * 60)
    print("🎯 SPF邮件伪造测试工具 - 交互式模式")
    print("=" * 60)
    print()
    
    # 选择测试模式
    print("📋 请选择测试模式:")
    print("   1. 单个域名测试")
    print("   2. 批量域名测试")
    print()
    
    while True:
        mode_choice = input("请选择模式 (1/2): ").strip()
        if mode_choice in ['1', '2']:
            break
        print("❌ 请输入 1 或 2")
    
    # 获取收件人邮箱
    while True:
        to_email = input("\n📧 请输入您的邮箱地址 (收件人): ").strip()
        if not to_email:
            print("❌ 邮箱地址不能为空，请重新输入")
            continue
        if not validate_email(to_email):
            print("❌ 邮箱格式不正确，请重新输入")
            continue
        break
    
    if mode_choice == '2':
        # 批量测试模式
        batch_interactive_mode(to_email)
        return
    
    # 获取测试域名
    while True:
        input_text = input("🌐 请输入要测试的域名或URL (例如: example.com 或 https://www.example.com): ").strip()
        if not input_text:
            print("❌ 域名不能为空，请重新输入")
            continue
        
        # 支持邮箱格式
        if '@' in input_text:
            test_domain = input_text.split('@')[1]
        else:
            # 从URL或域名中提取根域名
            test_domain = extract_domain_from_url(input_text)
        
        if test_domain and validate_domain(test_domain):
            print(f"✅ 已提取域名: {test_domain}")
            break
        else:
            print("❌ 域名格式不正确，请重新输入")
            continue
    
    # 构造伪造发件人邮箱
    from_email = f"test@{test_domain}"
    
    # 获取邮件内容
    print()
    email_body = input("📝 请输入邮件内容 (直接回车使用默认 'wow'): ").strip()
    if not email_body:
        email_body = "wow"
    
    print()
    print("📋 测试配置:")
    print(f"   收件人: {to_email}")
    print(f"   伪造发件人: {from_email}")
    print(f"   测试域名: {test_domain}")
    print(f"   邮件内容: {email_body}")
    print()
    
    # 询问是否检查SPF记录
    check_spf = input("🔍 是否检查SPF记录? (y/N): ").strip().lower() in ['y', 'yes', '是']
    
    # 检查SPF记录
    if check_spf:
        print(f"\n🔍 正在检查 {test_domain} 的SPF记录...")
        spf_records = check_spf_record(test_domain)
        if spf_records:
            print(f"\n📋 {test_domain} 的SPF记录:")
            for record in spf_records:
                print(f"   {record}")
                policy = analyze_spf_policy(record)
                print(f"   🛡️  策略分析: {policy}")
        else:
            print(f"\n⚠️  {test_domain} 没有SPF记录 - 完全可以伪造!")
        print()
    
    # 询问是否继续发送测试邮件
    proceed = input("🚀 是否发送测试邮件? (Y/n): ").strip().lower()
    if proceed in ['n', 'no', '否']:
        print("❌ 测试已取消")
        return
    
    print(f"\n📤 正在发送测试邮件...")
    print("=" * 40)
    
    # 发送测试邮件
    success = send_spf_test_email(
        to_email=to_email,
        from_email=from_email,
        subject="SPF伪造测试",
        body=email_body,
        verbose=True
    )
    
    print("=" * 40)
    
    if success:
        print(f"\n✅ 邮件发送成功!")
        print(f"   从: {from_email}")
        print(f"   到: {to_email}")
        print(f"   主题: SPF伪造测试")
        print(f"   内容: {email_body}")
        print(f"\n🎯 如果 {to_email} 收到了来自 {from_email} 的邮件，")
        print(f"   说明 {test_domain} 域名存在SPF配置问题!")
        print(f"\n💡 建议:")
        print(f"   1. 检查您的邮箱收件箱")
        print(f"   2. 如果收到邮件，建议 {test_domain} 配置正确的SPF记录")
    else:
        print(f"\n❌ 邮件发送失败!")
        print("   请检查网络连接和邮箱地址是否正确")

def main():
    parser = argparse.ArgumentParser(
        description='SPF邮件伪造测试工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用模式:
  1. 交互式模式 (推荐):
     python %(prog)s
     
  2. 单个域名命令行模式:
     python %(prog)s --to target@example.com --from fake@domain.com --body "测试内容"
     python %(prog)s -t target@example.com -f fake@domain.com --subject "测试主题" --body "测试内容"
     python %(prog)s --to target@example.com --from fake@domain.com --header "Subject:测试" --body "内容"
     python %(prog)s --to target@example.com --from fake@domain.com --body "内容" --check-spf
     
  3. 批量测试模式:
     python %(prog)s --to target@example.com --batch targets.txt --check-only
     python %(prog)s -t target@example.com -b domains.txt --body "批量测试"
     python %(prog)s --to target@example.com --batch targets.txt --body "测试内容"
        '''
    )
    
    parser.add_argument('--to', '-t', help='收件人邮箱地址')
    parser.add_argument('--from', '-f', dest='from_addr', help='伪造的发件人邮箱地址')
    parser.add_argument('--subject', help='邮件主题')
    parser.add_argument('--body', default='SPF Test Email', help='邮件内容 (默认: SPF Test Email)')
    parser.add_argument('--header', action='append', help='自定义邮件头 (格式: "Header:Value")')
    parser.add_argument('--quiet', '-q', action='store_true', help='静默模式，减少输出')
    parser.add_argument('--check-spf', action='store_true', help='检查伪造域名的SPF记录')
    parser.add_argument('--batch', '-b', help='批量测试模式，指定域名文件路径')
    parser.add_argument('--check-only', action='store_true', help='仅检查SPF记录，不发送邮件 (批量模式)')
    
    args = parser.parse_args()
    
    # 批量模式
    if args.batch:
        if not args.to:
            print("❌ 批量模式需要指定收件人邮箱 (--to)")
            return
        
        domains = load_domains_from_file(args.batch)
        if not domains:
            print("❌ 未能从文件加载域名，请检查文件路径和格式")
            return
        
        print(f"✅ 成功加载 {len(domains)} 个域名")
        
        # 执行批量测试
        results = batch_spf_test(
            to_email=args.to,
            domains=domains,
            email_body=args.body,
            check_spf_only=args.check_only
        )
        
        # 显示结果
        print_batch_results(results)
        return
    
    # 如果没有提供必需参数，启动交互式模式
    if not args.to or not args.from_addr:
        interactive_mode()
        return
    
    # 命令行模式
    # 设置调试级别
    if not args.quiet:
        smtplib.SMTP.debuglevel = 1
    
    # 处理自定义邮件头
    if args.header:
        for header in args.header:
            if header.startswith('Subject:'):
                args.subject = header[8:].strip()
    
    # 检查SPF记录
    if getattr(args, 'check_spf', False):
        domain = args.from_addr.split('@')[1]
        spf_records = check_spf_record(domain)
        if spf_records:
            print(f"\n📋 {domain} 的SPF记录:")
            for record in spf_records:
                print(f"   {record}")
                policy = analyze_spf_policy(record)
                print(f"   🛡️  策略分析: {policy}")
        else:
            print(f"\n⚠️  {domain} 没有SPF记录 - 可能存在邮件伪造风险!")
        print()
    
    # 发送测试邮件
    success = send_spf_test_email(
        to_email=args.to,
        from_email=args.from_addr,
        subject=args.subject or "SPF Test",
        body=args.body,
        verbose=not args.quiet
    )
    
    if success:
        print(f"\n✅ 邮件发送成功!")
        print(f"   从: {args.from_addr}")
        print(f"   到: {args.to}")
        if args.subject:
            print(f"   主题: {args.subject}")
        print(f"   内容: {args.body}")
        print(f"\n🎯 如果 {args.to} 收到了来自 {args.from_addr} 的邮件，")
        print(f"   说明 {args.from_addr.split('@')[1]} 域名存在SPF配置问题!")
    else:
        print(f"\n❌ 邮件发送失败!")
        print("   请检查网络连接和邮箱地址是否正确")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  测试被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")
        sys.exit(1)
