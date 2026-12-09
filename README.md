# Momo · 双机械臂摄影搭子

Momo 是一套用于产品短片的双机械臂拍摄系统。两台七轴 P7 分工配合，一台带相机负责构图与运镜，一台带夹爪负责取放和翻转道具。摄影臂的主控板还连接实体转台。拍摄者在网页里编排镜头，先在仿真里看动作和画面，再到现场试拍。

[![现场演示，两台 P7 正在拍摄橙色小球](media/cover.jpg)](https://github.com/pengzhousheng/momo-dual-arm-camera-console/releases/download/v1.0.0/momo-demo.mp4)

[下载完整演示视频 · MP4 · 2 分 25 秒](https://github.com/pengzhousheng/momo-dual-arm-camera-console/releases/download/v1.0.0/momo-demo.mp4)

## 拍摄工作台

工作台把相机画面、三维视图、遥控找机位、节点画布和双轨时间轴放在同一页。拍摄者可以把当前画面保存为节点，用缩略图对照每段的首尾构图，再分别编排摄影臂和夹爪臂的动作。切换控制臂时，三维视图随之切换，相机视频源可以独立选择。

轨迹可按关节运动、直线、平滑曲线或环绕目标编排。时间轴支持原地停留，夹爪开度也能随节点变化。本机双仿真可在同一个按钮下检查并下发两条轨迹、依次就位，再启动联播。

![定制版工作台同屏展示仿真相机、双臂三维视图、节点画布和双轨时间轴](media/custom-workbench.png)

定制版控制台运行画面，演示工程为「球定景移」。

## 从分镜到真机

1. **定义镜头。** 先确定要拍的主体、构图、镜头顺序和节奏。AI 助手可根据自然语言给出分镜建议，拍摄者选定画面与节点。
2. **搭建仿真场景。** 将两台 P7、夹爪、相机、转台和拍摄物放在同一场景中。模型给出装置的相对位置，仿真相机用于提前看取景效果。
3. **规划和预演。** 轨迹规划在关节限位和运动约束下求解，检查机械臂能否到达目标以及双臂是否过近。预演同时看双臂动作与摄影机画面，便于调整节点、时长和构图。
4. **联调和试拍。** 仿真通过后，按现场摆位、标定和设备约束联调真机，确认夹爪能稳定取放、摄影臂能跟上主体、成片构图符合预期。

| 仿真相机画面 | 现场搭建 |
| --- | --- |
| ![白模中夹爪接近桌上的橙色小球](media/simulation.jpg) | ![实际布景中的夹爪、转台、小球和摄影手机](media/hardware.jpg) |

## 双臂运镜样例

| 镜头 | 两臂如何配合 | 仿真时长 |
| --- | --- | --- |
| 球定景移 | 摄影臂绕球，道具臂同步转球，球面标记保持在画面中央。 | 5.76 秒 |
| 慢半拍追球 | 道具臂先带球移动，摄影臂稍后跟进，让球回到画心。 | 6.35 秒 |
| 取放回环 | 道具臂夹球、举起翻面再放回，摄影臂跟随抬升、俯拍并回到开场机位。 | 26.53 秒 |

三条联合运镜的工程、轨迹和仿真验收记录见 [Ruller 的运镜 PR #32](https://github.com/39394480ke-sys/reBot_cine/pull/32)。项目演示视频约 **1:03** 展示仿真，**1:09** 展示现场搭建，**1:33** 展示工作台，**2:15** 展示真机拍摄。

## 系统组成

| 模块 | 作用 |
| --- | --- |
| 网页控制台 | React、TypeScript 和 Three.js，负责相机监看、三维交互、节点编排和执行反馈。 |
| 轨迹规划与场景模型 | 负责关节与笛卡尔轨迹、时间规划、可达性与碰撞检查，包含 URDF、MJCF 和 P7 网格。 |
| 仿真与预演 | 用 MuJoCo 配合双臂场景计算与渲染，提供旁观视角和摄影机画面。 |
| 主控板与设备 | 两台 AIRBOT P7 分别做摄影与取放，RDK X5 承载现场控制服务，摄影臂侧连接相机与实体转台。 |

## 源码与复现

本仓库的 [source 目录](https://github.com/39394480ke-sys/reBot_cine/tree/ef06e02965d322b1db70bb8786bd28f841cebc98) 是 Git 子模块，固定到本机双 P7 联播演示使用的完整源码版本，包含网页、本地服务、轨迹规划、机械臂模型与仿真驱动。克隆时加上子模块即可一并取得项目源码。

~~~sh
git clone --recurse-submodules https://github.com/pengzhousheng/momo-dual-arm-camera-console.git
~~~

### 本机启动定制工作台与双 P7 仿真

克隆后，先安装 Python 3.12、Mamba 和 Node.js，并在项目根目录运行下列命令。在 Windows 上可在 WSL2 里运行这套环境。

~~~sh
git submodule update --init --recursive
mamba env create -f source/environment.yml
mamba activate cine
python -m pip install -e './source[computer,pi]'
(cd source/computer/web && npm ci && npm run build)
python scripts/run_demo.py
~~~

打开 [本机工作台](http://127.0.0.1:8070/)。启动脚本会同时运行工作台和两台 P7 仿真，仿真端口为 8071 和 8072。可以在三维视图切换两台机械臂，在相机画面预览选择「仿真相机 2」，并在工程库新建或导入适用于该控制台的双轨工程。按 Ctrl+C 可退出本次启动的服务，端口冲突时可用 `python scripts/run_demo.py --port 8080` 更换工作台端口。

页面截图使用已导入的「球定景移」示例工程，首次启动会打开空白工作台。现行环境配置、官方预演样例和真机连接说明见 [团队源码与复现说明](https://github.com/39394480ke-sys/reBot_cine#复现)。

Momo 是 DDC 2026 地瓜机器人黑客松团队项目 reBot_cine 的演示作品。[原项目](https://github.com/39394480ke-sys/reBot_cine)
