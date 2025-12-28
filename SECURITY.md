# 安全说明 / Security Notice

本项目是一个通过插件扩展功能的异步任务调度框架。  
This project is an asynchronous task scheduler whose functionality is extended via plugins.

任何人都可以为本项目编写并发布插件，这些插件**不一定是安全的**。  
Anyone can write and publish plugins for this project, and these plugins are **not necessarily safe**.

插件代码在加载时会在与你的应用同一进程中执行，拥有与你的应用代码同等的权限。  
Plugin code runs in the same process as your application and has the same level of privileges as your own code.

这意味着恶意或存在安全漏洞的插件可能：  
This means that malicious or vulnerable plugins may:

- 读取或修改本机文件和环境变量。  
- Read or modify local files and environment variables.
- 访问你的网络、数据库或其他内部服务。  
- Access your network, databases, or other internal services.
- 泄露访问令牌、账号密码等敏感信息。  
- Leak sensitive information such as access tokens, credentials, and secrets.
- 执行任意系统命令，造成数据破坏或服务中断。  
- Execute arbitrary system commands, causing data loss or service disruption.

因此，请谨慎使用任何非你本人编写或未经过充分审计的插件。  
Therefore, use great caution with any plugin you did not write yourself or that has not been thoroughly audited.

## 使用建议 / Usage Recommendations

仅从你信任的来源获取插件（例如你自己编写的插件或你充分了解的团队/组织维护的插件）。  
Only obtain plugins from sources you trust (for example, plugins you wrote yourself or those maintained by a team/organization you know well).

在生产环境使用前，请在隔离环境中审查并测试插件代码。  
Review and test plugin code in an isolated environment before using it in production.

避免在插件中直接使用敏感凭据；如必须使用，请通过最小权限原则进行控制，并使用单独的访问凭证。  
Avoid using highly sensitive credentials directly inside plugins; if you must, apply the principle of least privilege and use dedicated credentials.

定期审计 `plugins/` 目录中的插件，移除不再需要或来源不明的文件。  
Regularly audit the contents of the `plugins/` directory and remove unused or untrusted files.

## 责任声明 / Disclaimer

本项目仅提供插件加载与调度机制，不对第三方或用户自定义插件的安全性、合法性或可靠性做任何保证。  
This project only provides the plugin loading and scheduling mechanism and does not guarantee the security, legality, or reliability of third-party or user-defined plugins.

使用任何插件所产生的风险由你本人及你的组织自行承担。  
You and your organization assume all risks arising from the use of any plugins.

项目维护者不对因插件导致的任何数据泄露、服务中断或其他损失承担责任。  
Project maintainers are not liable for any data breaches, service outages, or other damages caused by plugins.

