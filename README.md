# 通用机场签到😍<br/>
>只要机场网站''' Powered by SSPANEL ''',就可以进行签到。要确认是否是''' Powered by SSPANEL '''，在机场首页滑倒最底端就可以看到。例如：
![Y0}SY$J`8837H8T5GXM1DZY](https://user-images.githubusercontent.com/21276183/214764546-4f66333a-cb9b-420e-8260-697d26fb4547.png)
## 作用
>每天进行签到，获取额外的流量奖励

## 推送方式
  🚀🚀使用 [Server酱](https://sct.ftqq.com) 微信推送（免费版每天 5 条额度）。
  - 从环境变量 `SERVERCHAN_SENDKEY` 读取 SendKey；未设置则跳过推送，并提示获取地址。
  - 每天任务结束后只发 **1 条** Markdown 结果摘要（多账号自动合并）。
  - 支持旧版 `sctapi.ftqq.com` 和 `sctp` 开头的 `push.ft07.com` 通道。
  - SendKey 不硬编码、不打印、不写入日志，也不要提交到 git。

# 部署过程
 
1. 右上角Fork此仓库
2. 到 https://sct.ftqq.com 免费获取 SendKey（每天 5 条额度）
3. 到`Settings`→`Secrets and variables`→`Actions` 新建以下机密：

| 参数   | 是否必须  | 内容  | 
| ------------ | ------------ | ------------ |
| URL | 是  | 机场网站地址，例如 https://example.com，尾部不要加 `/` |
| CONFIG| 是  | 账号密码，一行账号一行密码  |
| SERVERCHAN_SENDKEY  | 否  | Server酱 SendKey（留空则不推送）  |

本地运行时直接设置同名环境变量即可：
```bash
export SERVERCHAN_SENDKEY="你的SendKey"
python3 ./main.py
```

4. 到`Actions`中创建一个workflow，运行一次，以后每天项目都会自动运行。<br/>
5. 最后，可以到Run sign查看签到情况，同时也会将汇总结果推送到Server酱。
