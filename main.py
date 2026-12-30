import requests
import json
import os
import re

import serverchan


url = os.environ.get('URL')
config = os.environ.get('CONFIG')

login_url = f'{url}/auth/login'
check_url = f'{url}/user/checkin'


def mask_user(user):
    """摘要中脱敏账号，避免完整邮箱出现在推送正文。"""
    if '@' in user:
        name, domain = user.split('@', 1)
        shown = name[:2] + '***' if len(name) > 2 else name[0] + '***'
        return f'{shown}@{domain}'
    return user[:2] + '***' if len(user) > 2 else '***'


def extract_result(msg):
    """提取「获得了 xxx 流量」作为推送标题；未读到流量时返回空串。"""
    text = str(msg).strip()
    text = re.sub(r'^签到结果\s*[:：]\s*', '', text).strip()
    match = re.search(r'(?:您)?获得了[^。！!；;\n]*?流量[。.]?', text)
    if match:
        return re.sub(r'^您', '', match.group(0))
    return ''


def sign(order, user, pwd):
    """执行单个账号登录+签到，返回结果字典（不推送）。"""
    session = requests.session()
    header = {
        'origin': url,
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    }
    data = {
        'email': user,
        'passwd': pwd
    }

    print(f'=== 账号 {order+1} 进行登录... ===')
    print(f'账号：{mask_user(user)}')

    try:
        res = session.post(url=login_url, headers=header, data=data).text
        response = json.loads(res)
        print(f"登录结果: {response.get('msg')}")

        res2 = session.post(url=check_url, headers=header).text
        result = json.loads(res2)
        content = result.get('msg', '无返回信息')
        print(f"签到结果: {content}")
        ok = True
    except Exception as ex:
        content = f'签到失败，错误原因: {ex}'
        print(content)
        ok = False

    print(f'=== 账号 {order+1} 签到结束 ===\n')
    return {
        'order': order + 1,
        'user': mask_user(user),
        'ok': ok,
        'msg': str(content),
        'result_text': extract_result(content) if ok else '',
    }


def build_summary(results):
    """把全部账号结果合并成 1 条 Markdown 摘要，标题取纯签到结果。"""
    total = len(results)
    success = sum(1 for item in results if item['ok'])
    success_results = [item['result_text'] for item in results
                       if item['ok'] and item.get('result_text')]
    if success_results:
        title = success_results[0]
    elif any(item['ok'] for item in results):
        title = '今日已签到'
    else:
        title = '签到失败'
    lines = [f'### 共 {total} 个账号，成功 {success} 个，失败 {total - success} 个', '']
    for item in results:
        status = '成功' if item['ok'] else '失败'
        lines.append(f"- 账号{item['order']}（{item['user']}）：{status} — {item['msg']}")
    return title, '\n'.join(lines)


if __name__ == '__main__':
    if not url:
        print('错误：未设置 URL 环境变量')
        exit(1)
    if not config:
        print('错误：未设置 CONFIG 环境变量')
        exit(1)

    configs = config.splitlines()
    if len(configs) % 2 != 0 or len(configs) == 0:
        print('配置文件格式错误（账号和密码需成对出现）')
        exit(1)

    results = []
    user_quantity = len(configs) // 2
    for i in range(user_quantity):
        user = configs[i*2]
        pwd = configs[i*2+1]
        results.append(sign(i, user, pwd))

    # 任务结束只推送 1 条汇总，不逐账号推送
    title, desp = build_summary(results)
    serverchan.send(title, desp)
