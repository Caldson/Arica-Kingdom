# Arica Kingdom 0.1.0v

自由 3D 第三人称城市生存游戏。地图为阿丽卡国伊吾市术枯区，154 平方公里。

- 售价：**750.00 VTX**
- 上架：Vitual XRing 商店、VShop
- 可执行文件：`dist/Arica Kingdom.exe`（单文件，Windows 10/11 64 位）

![cover](assets/cover.png)

## 运行

直接双击 `Arica Kingdom.exe`。首次启动会解压运行库，可能需要几秒钟。

> 如果从带有 Windows 沙箱权限标记的目录（例如某些自动化工作区）启动时提示
> `Could not create temporary directory!`，把 exe 复制到桌面或“下载”文件夹再运行即可。
> 也可以对 exe 执行一次：`icacls "Arica Kingdom.exe" /setintegritylevel Medium`。

从源码运行：

```powershell
python -m pip install -r requirements.txt
python src\main.py
```

截图模式（无需操作，自动出图后退出）：

```powershell
python src\main.py --preset high --shot shots/out.png --hour 16.4 --play --pos=20,-6 --look=60,40
```

## 操作

| 按键 | 功能 |
| --- | --- |
| WASD / 鼠标 | 移动 / 视角 |
| Shift / Space | 冲刺 / 跳跃 |
| E | 互动：进店、进地铁、租共享单车、打工、看告示 |
| F1 | 帮助 |
| F2 或 1/2/3 | 切换低配 / 中配 / 顶配 |
| F4 | DLC 商店 |
| F5 | 保存 |
| Esc | 暂停菜单 |

## 已实现内容

- **城市**：22 条命名道路、636 栋程序化建筑、远景天际线、人行道、路灯、树、停放车辆、行人。
- **真实时间与天气**：直接读取本机时区时间；通过 Open-Meteo / ip-api 拉取所在地实时天气，离线时用缓存与默认值。
- **生存**：100 HP / 100% 饱食度；饥饿归零掉血，吃饱回血；商店购买食物、饮料、药品。
- **可进入的商店（33 家）**：推门进入室内，货架、冷柜、收银台和店员都在；可买商品、应聘收银员（5 分钟 $10）。
- **地铁 1 号线**：三奇站 — 伊甸路站（五区站、北海道站、雨特萨大学站施工中、围栏封闭）。
  - 售票机买票（$1）→ 闸机 → 楼梯/电梯下站台 → 等车 → 车门开启时上车 → 真车厢内乘坐 → 到站下车。
  - 首班 6:00、末班 22:00；三奇—伊甸路约 3 分钟。
- **房产**：东河物业花 $100 买下东河小区一居室，可回家睡觉存档、开冰箱吃东西。
- **打工**：收银员 $10/5 分钟（店内应聘）；超市宣传员 $5/5 分钟（7 个招募处）。
- **共享单车**：38 个站点，1.5$/分钟，按各站营业时间租还。
- **学校作息**：雨特萨大学 6:00–6:20 进校、18:00–18:20 放学；两所小学按早自习 7:25–8:19、放学 16:15–16:45、社团 17:15–17:30 / 18:15–18:30 生成穿校服的学生。
- **地标**：查尔特广场（五区）、北海道 3 级保护景区（含湖与山林）、3 个公园、4 个小区、2 所小学。
- **画质三档与帧率**：
  - 低配：只渲染/操控 50 m 半径，分辨率 0.6×，帧率上限 30；
  - 中配：100 m 半径，1.0×，上限 300；
  - 顶配：2000 m 半径 + 地铁，远景天际线，无上限。
  - 左上角实时显示 FPS、当前档位。
- **DLC**：光影同捆包 200.00 VTX（原价 210.00）、光追 200.00、影子支持 10.00。
  - 影子支持：动态阴影贴图（建筑/道具/地面/角色）；
  - 光追：平面反射（湿地面、玻璃、水面）+ 更高环境反射。
  - 也可在游戏内 F4 商店用 VTX 账户购买（需要联网与 VTX 账号）。
- **存档**：`%APPDATA%\AricaKingdom\save.json`；DLC 权益存于 `entitlements.json`。

## DLC 定价（与商店一致）

| 名称 | 价格 | 上架 |
| --- | --- | --- |
| Arica Kingdom 光影同捆包 | 200.00 VTX（原价 210.00，省 10.00） | XRing 商店、游戏内 |
| Arica Kingdom 光追 | 200.00 VTX | XRing 商店（同捆/独立）、游戏内 |
| Arica Kingdom 影子支持 | 10.00 VTX | XRing 商店（同捆/独立）、游戏内 |
| 度假岛 | 1000.00 VTX | 无（暂未上架） |
| 地铁号线集合（2–6 号线） | 2250.00 VTX（原价 2500.00） | 无（暂未上架） |

## 工程结构

```
src/main.py              入口
src/arica/app.py         游戏主循环、状态、HUD、交互
src/arica/gfx.py         OpenGL：天空/建筑/道具/水面/阴影/反射/后处理
src/arica/city.py        程序化城市、地标、碰撞盒、区块流式加载
src/arica/world.py       地图数据：22 条道路、33 家商店、38 个单车站、地铁线
src/arica/interiors.py   商店/站厅/站台/车厢/住宅室内场景
src/arica/metro.py       1 号线时刻表与列车模拟
src/arica/actors.py      玩家、第三人称相机、角色渲染、行人、学生作息
src/arica/systems.py     真实时钟、实时天气、天空配色
src/arica/ui.py          标题/暂停/商店/售票/DLC 等菜单
src/arica/text.py        CJK 字形图集与 UI 绘制
tools/make_assets.py     封面、图标、DLC 图
build/                   版本信息与 PyInstaller 工作目录
```

构建：

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --icon assets/icon.ico ^
  --name "Arica Kingdom" --version-file build/version_info.txt --paths src ^
  --collect-submodules moderngl_window --collect-all pyglet ^
  --hidden-import tkinter --hidden-import PIL --distpath dist src/main.py
```

## 商店接入

- Vitual XRing：`shop.json` 新增「游戏」分类（游戏本体 + 3 个 DLC），
  商店页 `arica-kingdom.html`，图片在 `images/arica-kingdom*.png`，
  安装包在 `downloads/games/AricaKingdom.exe`。
- VShop：`VShop APP/games.json` 与 `Vitual XRing/downloads/VShop-games.json`
  已加入 `arica-kingdom`（750.00 VTX，下载地址指向 AricaKingdom.exe）。

## 已知限制

- 帧率目标取决于显卡：在 Intel Arc Pro 集显上实测中配约 60–180 FPS、顶配约 50–90 FPS。
  三档的渲染半径、分辨率、帧率上限按设计生效，但"顶配 750–2700 FPS"需要更强硬件或进一步降载。
- 商店前台购买 DLC 后不会自动写入本机权益文件；游戏内 F4 商店购买会立即解锁。后续可接 API 下发权益。
- 度假岛与 2–6 号线按需求标注为「无」（未上架），线路数据已预留，暂不开放购买与乘坐。
