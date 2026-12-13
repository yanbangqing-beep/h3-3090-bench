# 家里 3090 的片子怎么拿到 Mac（2026-12-13 打通）

之前一直以为拿不回来。实测可行，走「家里写云盘 → Mac 读挂载」：

1. 家里机器 `/home/hunter/阿里云盘` 是可写的（CloudFS 8.6T，`touch` 测试 OK）。
2. 家里拷贝：
   `mkdir -p "/home/hunter/阿里云盘/影视/_x-media" && cp <片子> "/home/hunter/阿里云盘/影视/_x-media/<名字>.mp4"`
3. Mac 挂载 `/Volumes/dav/阿里云盘Open/影视/_x-media/` 大约 **90 秒**后出现。（第一次 60 秒内看到的是半截文件，别急着拷。）
4. **必须核对 md5**：`md5 -q` 两边一致再拷进 `output/x-media/`。半截文件也能被复制成功，只是哈希和大小都不对。

实测：`32-ref2va-4step-dense-720x1280-15s.mp4` 8,959,294 字节、md5 `964b9e948760faafa906c53bc7e0ca80`，两端一致。

顺带确认：`tools/x-post.js` 的 `image` 字段吃 `.mp4`（正则 `\.(mp4|mov|webm)$` 走视频上传），所以队列条目直接把 `image` 指向 mp4 就能发视频。

以前记的「云盘只读」只对 Mac 侧成立；家里那台是读写都行。
