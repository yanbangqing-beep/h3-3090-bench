# 个人简介（bio）与改写方法

## 现行 bio（2026-12-11 19:22 生效，已回读主页核对）

```
单卡 3090 跑 MiniMax H3：每晚一条实测，正结果和负结果都发。时间码、声音锚点、显存与步数的数据全在下面链接。
```

- 旧版是「🎬 单卡 3090 · MiniMax H3 实测 / ⏱ 15 秒片 2 步 80s / 4 步 126s / 📐 时间码切点间隔 ≥2 秒可靠 / 🔗 全部数据与负结果 ↓ GitHub」。
- 换掉的理由：旧版把四个数字塞进简介，陌生人看不懂 80s 指什么；新版先说「我是干嘛的、每晚更什么、负结果也发」，数字留在帖子里。
- 链接仍是 `https://github.com/yanbangqing-beep/h3-3090-bench`（简介里的 `http://` 是 X 自动写的，不用管）。

## 改 bio 的正确做法（踩过坑）

- 入口：`https://x.com/settings/profile`；字段是 `textarea[name="description"]`（**不是** `UserDescription`，那个是主页展示层）；保存按钮 `button[data-testid="Profile_Save_Button"]`，必须 CDP 坐标点击。
- **坑：CDP 发 `Cmd+A`（modifiers=4）在这个 textarea 里不选中文本**，`Input.insertText` 会插在光标处——第一次改完的结果是旧简介 + 新简介拼在一起被截到 160 字。
- 正确做法：用原生 setter 赋值再派发 `input` 事件（React 受控组件只认这个）：
  ```js
  const el = document.querySelector('textarea[name="description"]');
  const setter = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value").set;
  el.focus(); setter.call(el, bio); el.dispatchEvent(new Event("input", { bubbles: true }));
  ```
- 改完必须回 `https://x.com/qing392372` 读 `[data-testid="UserDescription"]` 确认，不认设置页的回显。

## 19:55 换主页头图失败（记下来别重犯）

想给主页换一张 1500×500 的头图，写着「单卡 3090 跑 MiniMax H3 / 每晚一条实测」。图做好了：`output/x-cards/profile-header.png`，生成脚本 `make-header.py`。

但 `https://x.com/settings/profile` 上的 `input[type=file]` **只有三个，而且全部是头像**：

| 索引 | 实测结果 |
|---|---|
| 0 | 换掉的是**头像** |
| 1 | 换掉的是**头像** |
| 2 | 换掉的是**头像** |

三次都点 `Apply` → `Save`，结果头像每次都被换成头图裁切版；`a[href="/qing392372/header_photo"]` 一直是 `none`，说明头图根本没设置上。

点编辑页里那块 banner 区域（约 x=585, y=184）不会新增 input，应该是弹了系统文件选择框，CDP 的 `DOM.setFileInputFiles` 拿不到 handl。要真做这件事，得拦截 `Page.fileChooserOpened` 事件或走别的入口，今晚不再折腾。

**恢复办法（已验证）**：动手前先把头像另存
`curl -s -o /tmp/avatar-backup.png "https://pbs.twimg.com/profile_images/<id>/<name>_400x400.png"`
被换错后，用索引 1 重新上传备份、Apply、Save。核对用像素差，不用看图：
`ImageChops.difference(...)` 的 `ImageStat` 均值 `[0.0, 0.0, 0.0]`、`getextrema` 全 0 才算恢复原样（本次实测全 0）。

结论：改头像/头图这类操作，先备份、改完用像素差核对；头图目前没有可用路径，先不动。
