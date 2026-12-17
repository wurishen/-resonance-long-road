# iOS 云端构建与签名说明

当前阶段尚未生成 IPA。工程文件已建立，但 IPA 需要完成实际云端 macOS/Xcode 导出与签名验证。

## 必要条件
- macOS runner（例如 GitHub-hosted macOS runner，受账户额度和平台政策限制）
- Xcode
- 匹配项目 Godot 版本的 iOS export templates
- Apple Team / Bundle Identifier
- Apple 证书、私钥与 provisioning profile（用于设备安装或分发）

## 安全要求
签名证书、私钥、配置文件不得提交到 Git 仓库。后续应使用 GitHub Actions Secrets / encrypted files，并在日志中屏蔽敏感信息。

## 交付验收
只有满足以下条件才可标记 IPA 完成：
1. 云端构建任务成功；
2. IPA 文件确实存在且大小合理；
3. 签名验证通过；
4. 用户在目标 iPhone 上实际安装并启动成功。
