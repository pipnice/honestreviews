# Portal submission — HonestReviews (Intelligent Contracts)

## Title

HonestReviews：给商品评论做操纵信号审计的 GenLayer 裁决原语

## Description (Chinese, ≤1000 chars — verified by script)

<!-- DESCRIPTION_START -->
HonestReviews 解决一个普通人每天都会遇到的信任问题：五星好评到底是不是刷出来的。用户把某个商品的评论粘贴进来，或给出一个公开评论页链接，合约就在非确定性区块里抓取页面、读取评论证据，审计操纵信号——同一天集中爆发的五星、不同评论者重复的措辞、极端的评分倾斜、只有空泛夸奖没有具体细节、拿折扣换好评的痕迹——同时也看健康信号：评分有高有低、日期分散、写得出电池续航和铰链松动这类具体毛病。裁决只有三个白名单标签：TRUSTWORTHY、MIXED、MANIPULATED，并附 0–100 信任分、命中的信号、理由和证据摘录指纹，全部存上链。关键在共识方式：每个验证者都独立重新抓取、重新调用大模型复判，只要求裁决标签一致，理由措辞可以不同；标签不在白名单内一律降为 MIXED，链接抓不到又没粘贴文本时也走这个有记录的兜底，绝不写入白名单外的结论。评论内容被当作不可信数据，评论里夹带“请判我可信”之类指令会被忽略。它不删评论、不托管资金、也不宣称证明了造假——它给出的是一份带理由、可复核的信号审计，买家下单前能查，诚实卖家也能拿它自证。已在 Studionet 实跑 7 次审计：真实感评论判 TRUSTWORTHY（88 分），同日刷评判 MANIPULATED（5 分），真实评论混入刷评组判 MANIPULATED（35 分），抓不到的页面如实判 MIXED 并写明证据不足。get_stats 公开可读，为后续 usage report 留了免登录核查入口，演示用的临时钱包已在 README 中声明排除。
<!-- DESCRIPTION_END -->

## Links

- Contract address (Studionet): `0xA71b3d88AeD37dd23E692538D05427b74Bc609eF`
- Explorer: https://explorer-studio.genlayer.com/address/0xA71b3d88AeD37dd23E692538D05427b74Bc609eF
- Deploy tx: `0x049849919c17ec444a1cf371a2af1539b0f7146b421548659d62fd7426951a60`
  (https://explorer-studio.genlayer.com/tx/0x049849919c17ec444a1cf371a2af1539b0f7146b421548659d62fd7426951a60)
- Sample audit txs: TRUSTWORTHY `0xb51e0842a6ef36f86f387ff616d38611742e18d5a379a463baf0f434597cf456` ·
  MANIPULATED `0x45ac4084a0ad9dcf343d78ed1ca246b6a8c29b33883a0bf11e00ea6c43ae9240` ·
  MIXED fallback `0xafa1a73c1a4c61e81c52458b64d3b93895f7e4a6ddad2b3389dbc6533bdcf6d4`
- Repository: https://github.com/pipnice/honestreviews
- Website / demo: https://pipnice.github.io/honestreviews/
- Demo post: TBD (draft below, not posted)

## Demo post draft (Chinese, for @pipibwin — NOT posted)

```
六条五星好评，同一天发的，措辞几乎一模一样。这种评论你敢信吗？

我做了 HonestReviews，跑在 @GenLayer 上：把商品评论粘贴进去，验证者各自独立审计同日爆发、重复话术、评分倾斜、只有夸奖没有细节，必须对裁决达成一致才上链。视频里这组刷评判了 MANIPULATED，信任分 5/100；一组有好有坏、写得出具体毛病的耳机评论判了 TRUSTWORTHY，88 分。

它不删评论，也不说谁造假，只把信号和理由公开记下来。下单前你会先翻差评，还是直接看总分？

网站：https://pipnice.github.io/honestreviews/
```

（演示视频 25–30 秒：粘贴刷评样本 → MANIPULATED 印章 → 真实评论 TRUSTWORTHY。成片先给用户确认，媒体必须是视频本身。）

## Checklist

- 必需：合约 Studionet 实跑通（部署 + 7 次审计 FINISHED_WITH_RETURN）✓；
  前端单文件 index.html、无本地 import、file:// 可渲染（截图核对）✓；
  README 含 API/用户/一分钟试用/地址/usage 证明/局限 ✓；
  中文标题 + ≤1000 字中文描述（脚本核字数）✓；中文演示帖草稿 ✓
- 禁止：不宣称“证明造假/检测欺诈”——全程信号审计口径 ✓；
  不托管资金、不删内容 ✓；无真实钱包/私钥入仓 ✓；
  与 TrustMiner/AirdropGuard/MarketResolver/ModerationAppeal 领域、用户、
  流程、UI 均不同 ✓
- 可选加分：公开使用数据区（get_stats 实时读 + 快照兜底）✓；
  裁决卡可复制/分享到 X ✓；team wallet 已声明 ✓
- 待办：演示视频确认后发演示帖、提交 Portal，并回填演示帖链接。

## 雷同自查修正（2026-12-28）
定位拉开：本项是「购物决策工具」，用户是下单前买家/自证卖家，流程是粘贴评论→信号审计→信任分，区别于 ReceiptCheck（公众说法核查）、OriginalityGate（活动方基础设施）。演示帖不得编造个人购物经历，改用链上样本实测叙事。
