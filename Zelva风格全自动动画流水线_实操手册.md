# 《Zelva 风格全自动动画流水线 · 实操手册》

> **适用工具栈**：`Antigravity` + `Google Flow`（`Nano Banana Pro` / `Omni 1.2 Flash`）+ `Whisper` + `HyperFrames`  
> **实测样本**：`Seqvio Studio` 第一季 `EP01–EP07` 共 7 集完整 Shorts 成片  
> **核心理念**：爆款动画的护城河不是“一条神秘提示词”，而是**可复用、可质检、可跨风格迁移的工业级流水线**。

---

## 一、四层全自动动画生产架构

1. **Layer 01 · 零积分视觉锁死（`Nano Banana Pro` · 0 积分）**
   - 先生成 1 张**三视图人物设定母版**，锁死画风线条、色彩比例与胸口频道徽标（如 `S`）。
   - 后续 10 幕表演镜头全部挂入该母版（`Ingredients` 模式）直出，彻底消除跨镜头人物走样。
2. **Layer 02 · 完整表演幕直出（`Omni 1.2 Flash` · 11–14s/幕）**
   - 摒弃静态图 2.5D 纸片晃动与无声哑剧；在每集 **3 个反转高潮点** 直接生成角色原生英文开口台词 + 摔门/拍桌实录拟音。
3. **Layer 03 · 电影级声场与锁口型（`Whisper` + `FFmpeg` + `HyperFrames`）**
   - 自动抽取原片音轨并用 Whisper 测出角色开口精确毫秒窗；
   - 对话镜头死锁 **`1.000×` 原速**，前后旁白温柔微压避让；
   - 角色开口前 **`0.30s` 配乐骤降抽真空**，配乐采用 **CC-BY 4.0 三乐章可商用管弦乐**（零 Content ID 风险），母带统一锁死 **`-14.0 LUFS / True Peak ≤ -1.0 dBTP`**。
4. **Layer 04 · V6 电影海报封面 + 6+1 重自动化 QA 门禁**
   - 拒绝正面证件照摆拍；每集独立设计电影机位与双行几何标题；
   - 成片必须通过 `Lint 0/0`、`静态 2s 窗口 0`、`10fps 黑白闪 0`、`Seam MAE < 1.5`、`-14.0 LUFS` 与 `24 宫格 + 1fps 终检` 后方可发布。

---

## 二、实帧吸管锁色公式（黄金平衡三定律）

直接贴入角色母版与分镜提示词的风格基座：

```text
2D indie animation style inspired by Zelva Studio:
- Clean, thin, uniform black ink outlines with angular, slightly stylized facial proportions (NO realistic comic crosshatching, NO glossy 3D).
- Background: mid-value, low-saturation matte painted environments that recede quietly for spatial depth.
- Foreground characters: high-saturation, crisp color-blocked outfits (e.g., rust orange, mustard yellow, emerald pinstripe, crimson cloak) that pop immediately off the background.
- Subtle directional cinematic rim lighting and natural film grain.
```

---

## 三、双层原生品牌植入规范（告别角落水印）

1. **衣服徽标继承**：在 `Nano Banana Pro` 人物三视图母版左胸口直接绘制极简字母标（如 `S`），后续 `Ingredients` 视频自动继承。
2. **世界观道具直印**：每集挑选 **3–4 个正面平展的特写道具**（柠檬汁瓶、味噌汤碗、拍立得、写字板、酒店请柬），在提示词中写明：
   - `a bright yellow lemon squeeze bottle held facing the camera, clean flat front label clearly printed with "Seqvio" in simple bold lettering`
   - 避坑：切勿把文字印在剧烈褶皱/高速运动的物体上。

---

## 四、V6 电影海报级缩略图五大硬指标

1. **一集一机位，彻底告别千篇一律正面照**：交替使用「双侧人物阴影夹击 / 荒诞动作大特写 / 3/4 背身回头走远 / 铁栏幽闭低机位 / 烈火前景侧脸 / 画外递物偏轴 / 群像压迫感」。
2. **零粗黑描边 + 双行错落电影标题**：上小下大双行几何无衬线体（如 `PAID BY` / `BOTH SIDES`、`60 WITNESSES.` / `ZERO SPOKE.`），拒绝硬贴粗描边贴纸字。
3. **发丝/前景压字纵深**：让人物头顶发丝或前景元素轻微遮挡标题下沿，营造 A24 电影海报空间感。
4. **逆光与景深加倍**：封面光影反差与背景虚化比正片加重 `2×`，保证缩到 `110px` 手机小图依然 0.2 秒抓眼。
5. **只定格最荒诞的冲突正在进行时**：喷柠檬汁进眼睛、挟蒙娜丽莎溜出走廊、倒味噌汤溶锁、全镇 60 人冷眼沉默——绝不礼貌微笑摆拍。

---

## 五、六重自动化 QA 门禁与防风控三条红线

### 六重 QA 验收清单
- [ ] **G1 静态校验**：`hyperframes lint` 必须 `0 errors, 0 warnings`
- [ ] **G2 连续动态**：全片无超过 `2.0s` 的静止死画面
- [ ] **G3 零黑白闪**：`10fps` 扫描 `blank_frames == 0`（拦截隐形 5 帧黑屏）
- [ ] **G4 接缝零漂移**：跨模块 `Seam MAE < 1.5/255`，时长漂移 `0.0ms`
- [ ] **G5 广电响度**：最终 AAC 实测 `-14.0 ± 0.8 LUFS`，`TP <= -1.0 dBTP`
- [ ] **G6 全片目视**：核对 `24 宫格` + `1fps` 逐分钟图集，严防画风飘移与顶角误印 `24fps` 水印（**提示词严禁写 `24fps` 等帧率词**）

### 真实成本与防风控三条铁律
- **真实实测成本**：Google Flow 会员账号下，10 幕含原生开口的完整成片 7 集均耗约 **435 积分/集**（人物母版与 720p 无损导出消耗 **0 积分**；免费版 50 点/天无法支撑日更）。
- **红线 1（内容风控）**：提示词**严禁出现历史真实人物姓名与真实敏感地名**，改用时代与外貌特征描述。
- **红线 2（并发风控）**：单日连续高频生成 60+ 支易触人机验证（reCAPTCHA），务必采用**单幕自然慢节奏 + 按集冷却休整**。
- **红线 3（YouTube 发布红线）**：上传时「是否面向儿童」选 **否**，「是否仅限 18 岁以上」务必选 **否**（误勾 18+ 会直接锁死推荐流），且不要在标签里硬蹭其他创作者频道名。

---

## 六、如何把这套工厂一键迁移到其他爆款风格？

只需替换 **Layer 01 的参考帧与角色母版提示词**，后三层（表演幕调度、Whisper 锁口型与三乐章声场、V6 海报标准、6+1 QA 门禁）**100% 零改动复用**：

| 目标爆款赛道 | 对标参考风格 | 仅需替换的 Layer 01 资产 |
| :--- | :--- | :--- |
| **手绘悬疑故事** | Zelva Studio 风 | 冷峻单线 2D 角色三视图 + 黄金平衡锁色表 |
| **3D 火柴人喜剧/历史** | Rick's Clips 风 | 3D 材质场景 + 2D 极简火柴人混合设定卡 |
| **杂志/电影纪录片** | Vox / Fern 风 | 纸质纹理地图 / 低多边形 3D 场景与冷暖灯光预设 |
| **3D 机械/人体科普** | Zack D. Films 风 | 高质感 3D 剖面渲染材质参考板 |
| **像素块叙事短片** | Roblox Story 风 | 积木方块角色三视图 + 高饱和街景母版 |
