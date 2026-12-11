# IP 纯净度检测小工具

## 🌐 在线使用

**👉 [点这里打开网页版：https://ipchecker.px26.site/](https://ipchecker.px26.site/)**

备用地址：https://ssen0829.github.io/ip-purity-checker/

输一个 IP，看看它是住宅还是机房、干不干净、适不适合用来上 Claude。

> 分数只是参考估计，不能保证一定不被封号。住宅 IP 只能降低被认成机房的概率。

## 怎么用

### 网页版（最简单）

直接用浏览器打开 `index.html`，输入 IP 点「检测一下」，也可以点「查我的 IP」。

也可以部署到 GitHub Pages 上当一个小网站用。

### 命令行版

```bash
python3 ip-check.py 8.8.8.8
python3 ip-check.py            # 查自己的出口 IP
python3 ip-check.py 1.1.1.1 8.8.8.8
```

不需要装任何依赖，只用 Python 自带的标准库。

## 评分规则

满分 100 分：

| 情况 | 扣分 |
| --- | --- |
| 机房 / 托管 IP | -40 |
| 检测到代理 | -30 |
| 检测到 VPN | -25 |
| 检测到 Tor | -40 |
| 移动网络 | -10 |
| 风险分高 | -10 ~ -20 |
| ISP 名字里带 datacenter / hosting / cloud 等 | -15 |

- 90+：很纯净，像住宅宽带
- 70-89：良好，基本干净
- 50-69：一般，有机房特征
- 50 以下：风险高，很像机房或代理 IP，不建议用来上 Claude

## 数据来源

免费的 [ipquery.io](https://api.ipquery.io/)，不用 key，支持 HTTPS。

查到的字段包括：国家 / 城市、ISP、组织、ASN、时区、是不是机房 IP、是不是代理、是不是移动网络。

## 提醒

- 一个 IP 只给自己一个人用，固定一个地区别老换，最稳。
- 公用的、很多人共用的 IP 最容易被封：别人干了坏事，整个 IP 都黑了。
- 账号、IP、手机号、卡的地区尽量对得上。

## 文件

- `index.html`：网页版，打开就能用
- `ip-check.py`：命令行版
- `README.md`：本文件
