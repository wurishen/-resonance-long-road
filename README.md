# 《残响长路》iOS 原型工程

这是第一阶段的真实工程起点：Godot 4.x 3D 项目，目标平台为 iOS，最终交付目标是可安装 IPA。

## 当前原型包含
- 第三人称 3D 角色移动（键盘与屏幕触控按钮）
- 程序化搭建的中国校园灰盒场景
- 第三人称跟随摄像机
- 「意识感知」开关
- 可调查的第一处空间残响
- 基础移动端渲染配置

## 当前明确不是最终品质
主角目前使用胶囊体和球体作为临时占位模型，场景为灰盒/程序化几何。它用于验证核心技术链路和玩法，不代表最终二次元角色、美术或完整地图。

## 如何运行
使用 Godot 4.x 打开本目录中的 `project.godot`，运行主场景即可。桌面测试使用 WASD / 方向键移动，E 调查；触屏按钮用于手机操作。

## iOS / IPA
项目已按移动端渲染路径配置，但生成可安装 IPA 还需要：
1. Godot 对应版本的 iOS Export Templates；
2. macOS + Xcode 云端构建环境；
3. Apple 开发者签名材料（用于可正常安装/分发的签名构建）。

不要把未签名或未验证的导出包当成可直接安装的 IPA。

## 里程碑
- [x] M0：建立 Godot 工程与第一处可探索场景
- [ ] M1：验证云端 macOS 导出与签名流程
- [ ] M2：替换主角占位体，建立二次元角色资源管线
- [ ] M3：完善触屏移动、镜头控制、交互反馈
- [ ] M4：第一章校园灵异事件垂直切片


## iOS unsigned test build

The repository includes a macOS GitHub Actions workflow that exports an arm64 iOS app without Apple code signing and packages it as `Resonance-unsigned.ipa` for testing with a compatible signing utility. The IPA is a development prototype, not an App Store release.
