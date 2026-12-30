"""Server酱（ServerChan）微信推送模块。

仅从环境变量 SERVERCHAN_SENDKEY 读取 SendKey，不硬编码、不打印、不落盘。
获取地址：https://sct.ftqq.com（免费版每天 5 条额度）。
"""

import os
import re
import requests

ENV_NAME = "SERVERCHAN_SENDKEY"
GET_KEY_URL = "https://sct.ftqq.com"


def build_url(sendkey):
    """根据 SendKey 类型返回推送接口 URL。"""
    if sendkey.startswith("sctp"):
        match = re.match(r"^sctp(\d+)t", sendkey)
        if not match:
            raise ValueError("sctp 类型的 SendKey 格式不正确")
        uid = match.group(1)
        return f"https://{uid}.push.ft07.com/send/{sendkey}.send"
    return f"https://sctapi.ftqq.com/{sendkey}.send"


def _safe_text(text, sendkey):
    """脱敏：确保任何日志中都不会出现 SendKey。"""
    if sendkey:
        text = text.replace(sendkey, "***")
    return text


def send(title, desp="", sendkey=None, timeout=10):
    """发送一条 Server酱通知；成功返回 True，否则返回 False。

    title 必填且不能含换行（自动将换行折叠为空格）。
    desp 可选，支持 Markdown。
    任务结束调用一次即可，不要在循环中逐条推送。
    """
    key = sendkey if sendkey is not None else os.environ.get(ENV_NAME, "").strip()
    if not key:
        print(
            f"未设置环境变量 {ENV_NAME}，已跳过微信推送。"
            f"请到 {GET_KEY_URL} 免费获取 SendKey（每天 5 条额度），"
            f"并配置为环境变量 {ENV_NAME} 或 GitHub Actions Secret。"
        )
        return False

    clean_title = " ".join(str(title).splitlines()).strip()
    if not clean_title:
        raise ValueError("推送标题 title 不能为空")

    url = build_url(key)
    payload = {"title": clean_title, "desp": desp or ""}
    headers = {"Content-Type": "application/json;charset=utf-8"}

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=timeout)
        data = resp.json()
        if data.get("code") == 0:
            print("微信推送成功")
            return True
        print(f"微信推送失败：code={data.get('code')}, message={_safe_text(str(data.get('message', '')), key)}")
        return False
    except Exception as exc:
        print(f"微信推送请求失败：{type(exc).__name__}: {_safe_text(str(exc), key)}")
        return False
