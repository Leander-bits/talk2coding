# Step-by-Step Prompts

Send the first five prompts in order for a new project. For an existing project, go straight to the prompts for later work. Replace bracketed text in your message or add details in your own words. Check each result before moving on.

Send a prompt in either English or Chinese. Repository content is written in English regardless of the input language. The paired examples in this guide support both languages.

The AI maintains affected docs. Use `PROJECT.md` for goals, `DEVELOPMENT.md` for commands and verification, `ARCHITECTURE.md` for structure and decisions, and `docs/tasks/` for complex work. Keep the English README focused on the project, its layout, and essential links.

## Step 1: Define requirements and fill in the project docs

### English

```text
Read AGENTS.md, docs/PROJECT.md, and docs/DEVELOPMENT.md, then inspect the repository.
I want to build [describe the project in your own words].
Target users [who will use it]. The first version must support [core workflow]. Out of scope [excluded items].
Existing preferences or limits [platform, language, budget, and so on; leave blank if unsure].
Turn these into checkable acceptance criteria and fill in the project docs for me.
Separate confirmed facts, proposals, and open questions. Ask only about issues that affect implementation or approval.
For a complex task, create a record using docs/TASK_TEMPLATE.md. Handle a small task without a new file.
Confirm the requirements in this step. Application code comes later.
```

### Chinese

```text
请读取 AGENTS.md、docs/PROJECT.md 和 docs/DEVELOPMENT.md，检查当前仓库。
我要开发：[用自己的话描述项目]。
目标用户：[谁使用]。第一版必须完成：[核心流程]。本次不做：[排除项]。
已有偏好或限制：[平台、语言、预算等；不确定可留空]。
请提炼可检查的验收条件，由你填写项目文档，不要要求我手动编辑文件。
区分已确认事实、提议和未知项；只对影响实现或授权的关键问题提问。
复杂任务按 TASK_TEMPLATE.md 建任务记录，小任务不额外建文件。
这一步先确认需求，不写业务代码。
```

## Step 2: Choose the approach and code structure

### English

```text
Based on the confirmed requirements, recommend the simplest maintainable approach. Explain required dependencies and alternatives.
Describe the entry point, main workflow functions, inputs and outputs, reusable features, external services, and data boundaries.
Prefer one .py file for a simple Python project. Split a complex project by responsibility and explain the choice.
Follow the rules for top-level functions, the main() entry point, and using classes or abstract classes only where helpful.
Record the proposal in docs/ARCHITECTURE.md and wait for my approval before installing dependencies or implementing it.
```

### Chinese

```text
请基于已确认需求给出一个最简单可维护的推荐方案，说明必要依赖及替代选择。
说明入口、主要流程函数、输入输出、可复用功能，以及外部服务和数据边界。
Python 简单项目优先一个 .py，复杂项目按职责分文件；说明选择理由。
遵守禁止嵌套函数、main() 主入口和按需使用 class/抽象类的规则。
将提议记录到 docs/ARCHITECTURE.md，等待我确认；暂不安装依赖或实现。
```

## Step 3: Approve the approach and build a working skeleton

### English

```text
Use the approach you just recommended. I approve installing the required project-local dependencies you listed for it.
Build the smallest runnable skeleton and set up the relevant checks. Follow the repository's entry point and code organization rules.
Run the actual commands and record the environment, dependencies, startup, and checks in docs/DEVELOPMENT.md.
Update the structure and confirmed decisions. Keep README.md in English and briefly describe the project and its layout.
Follow the approval rules for new runtime dependencies outside the plan, high-impact actions, or external writes.
```

### Chinese

```text
采用你上一条推荐的方案，授权安装该方案明确列出的必要项目本地依赖。
建立最小可运行骨架和适用的检查配置，遵循仓库的入口与代码组织规则。
运行实际命令，把环境、依赖、启动及检查方式写入 docs/DEVELOPMENT.md。
更新结构与已确认决策，并更新英文 README.md，简要介绍本项目和结构。
新增方案外的运行时依赖、高影响操作或外部写入时，再按规则确认。
```

## Step 4: Build the smallest usable version

### English

```text
Build the smallest usable version that meets the confirmed requirements and acceptance criteria.
Organize workflow functions by business step and put shared logic in independent helpers. Keep function definitions at module level or as methods.
Cover input validation, the main flow, and needed failure handling. Keep unrelated features and early abstractions out of scope.
If an external service is not set up, use a clearly labeled mock and report that live integration is pending.
Add needed tests, run relevant checks, and update affected docs and task progress.
I approve local implementation and testing. Live paid calls, sends, publishing, and production writes require separate approval.
```

### Chinese

```text
请按已确认的需求和验收条件，完成最小可用版本。
按业务步骤组织流程函数，共用逻辑提取为独立辅助函数，不定义嵌套函数。
覆盖输入校验、正常流程和必要失败处理，避免无关功能和提前抽象。
外部服务尚未配置时使用明确标注的模拟实现，并说明真实集成尚未完成。
增加必要测试、运行相关检查，主动更新受影响文档和任务进度。
授权范围是本地实现与测试，不包括真实付费调用、发送、发布或生产写入。
```

## Step 5: Test, review, and check acceptance

### English

```text
Check each acceptance criterion. Run the relevant tests, static checks, and builds. Check the actual page if the project has a UI.
Review normal cases, edge cases, failures, data and permissions, compatibility, and repeated actions.
Check that people and AI can review the code, the entry point is clear, functions are not nested, and the file split fits the project's size.
Fix confirmed problems. Keep the existing check standards and avoid unrelated refactors.
Update the docs and task record. Report passes, failures, and unverified items with reasons. Label mock results as such.
```

### Chinese

```text
请逐条核对验收条件，运行适用的测试、静态检查和构建；有界面时检查真实页面。
审查正常、边界、失败路径，以及数据与权限、兼容性和重复操作风险。
检查代码是否便于人类/AI 审查，入口明确，没有嵌套函数，拆文件符合实际复杂度。
修复有证据的问题，不降低检查标准，不引入无关重构。
更新文档和任务记录，报告已通过、失败、未验证项及原因，不将模拟成功当成真实集成成功。
```

## Optional: Connect a live service

### English

```text
Connect [mock feature] to [service name and connection method].
Check official docs and required dependencies first. Then implement the adapter and error handling, and keep a mock for isolated tests.
Create an .env.example without secrets and write setup instructions. I will keep keys out of the conversation.
Explain the account steps needed for safe setup. Maintain the docs and code for me.
I approve integration work and isolated tests. Live call charges, sends, and production writes require separate explicit approval.
```

### Chinese

```text
请把[模拟功能]接入[服务名称及连接方式]。
先核对官方文档和必要依赖，再实现适配与错误处理，保留可隔离测试的模拟方式。
由你创建无秘密的 .env.example 和配置说明，不要求我把密钥粘贴到对话里。
说明安全配置所需的账号操作；文档和代码由你维护。
本次授权实现集成和隔离测试；真实调用费用、发送或生产写入另行明确授权。
```

## Optional: Verify a live service within a set scope

### English

```text
Local credentials are configured safely. Keep their contents private.
I approve one live check for [exact action], [exact target], and [test environment].
Allowed inputs and data [scope]. Maximum attempts or cost [limit].
Check the prerequisites first. Run the check within the approved scope and report the actual result.
If the result is uncertain, stop and update the verification record. Further retries or a wider target need approval.
```

### Chinese

```text
本地凭证已安全配置，请勿打印或读取展示其内容。
我授权这一次真实验证：动作[具体动作]，目标[准确目标]，环境[测试环境]。
允许的输入和数据范围：[范围]。次数或费用上限：[上限]。
先检查执行条件，在授权范围内验证并报告实际结果。
结果不确定时停止，不擅自重试或扩大目标，更新验证记录。
```

## After testing: Adjust a detail

### English

```text
After trying it, I want to change [describe the detail or show what happened].
Current behavior [what happens now]. Expected behavior [what I want].
Keep [behavior that must stay].
Make the smallest change. Check the change and the existing behavior it affects. Update related docs and any needed tests.
```

### Chinese

```text
我试用后希望调整：[描述细节或附上现象]。
目前表现：[现在怎样]。期望表现：[希望怎样]。
必须保留：[不能改变的行为]。
请做最小改动，验证该调整及受影响的原功能，更新相关文档和必要测试。
```

## After testing: Fix a bug

### English

```text
Problem [symptom and redacted error].
Steps to reproduce [actions or input]. Expected result [result]. Actual result [result].
Find the cause first. If possible, add a failing test that reproduces the issue, then fix it and verify the result.
Keep valid tests and check standards in place. Base the change on evidence and update the verification record and affected docs.
```

### Chinese

```text
出现问题：[错误现象与脱敏报错]。
复现步骤：[操作或输入]。预期结果：[结果]。实际结果：[结果]。
请先查明原因，条件允许时先增加能复现问题的失败测试，再修复并验证。
不要靠猜改、删除有效测试或放宽检查处理；更新验证记录和受影响文档。
```

## Later: Add a requirement

### English

```text
Add [new requirement] to the existing project. Acceptance criteria [checkable behavior].
Out of scope [excluded items]. Keep compatible [existing features or interfaces].
Check the impact and current structure, then update the project docs. Create a separate record for a complex task.
Complete and verify low-risk changes directly. Follow the approval rules for new dependencies or high-impact actions.
```

### Chinese

```text
在现有项目增加：[新需求]。验收条件：[可检查的行为]。
本次不做：[排除项]。保持兼容：[原有功能或接口]。
先检查影响范围和现有结构，补充项目文档；复杂任务建立独立任务记录。
低风险改动直接完成并验证，新增依赖或高影响操作按规则确认。
```

## Later: Clean up the code

### English

```text
Clean up [file or module] and preserve its public behavior.
Make the workflow clear and easy to review. Remove duplication and layers that add no value.
Keep functions out of other functions. Keep simple projects in one file. Split complex projects by responsibility and explain why.
Check existing behavior and tests first. Make the smallest cleanup, verify behavior, and update the architecture docs.
```

### Chinese

```text
请整理[文件或模块]，保持对外行为不变。
目标是流程清楚、代码精简、便于审查，去除重复和不必要的层次。
不要定义嵌套函数；简单项目保留单文件，已复杂的项目按职责拆文件并说明原因。
先检查现有行为和测试，再作最小整理，验证行为未变并更新结构文档。
```

## Later: Continue in a new session

### English

```text
Read the repository rules, project docs, and current task record. Check the repository state, then report what is done and what comes next.
Continue the original task within approval already granted. If new approval is needed, name the exact action and target.
Use the available records when past chat details are missing. Keep the progress and docs up to date.
```

### Chinese

```text
请读取仓库规则、项目文档及当前任务记录，复核仓库状态后说明已完成项和下一步。
按原任务继续已授权的独立工作；需要新授权时说明具体动作和目标。
信息不完整时不要假设过去的聊天内容，由你维护后续进度和文档。
```

## Later: Change a general rule

### English

```text
Add this agreement to the general rules [specific agreement].
Check for conflicts and edit only the affected rules and explanations.
Update AGENTS.md, run the sync script, and run it again with --check to verify the Copilot copy.
Update any affected project docs or prompts and handle the sync for me.
```

### Chinese

```text
请将这项约定加入通用规则：[具体约定]。
检查与现有规则是否矛盾，只修改本次要求涉及的规则与说明。
由你更新 AGENTS.md，执行同步脚本及 --check，确保 Copilot 副本一致。
如影响项目文档或提示词，一并更新；不要要求我手动同步文件。
```

Pushing or deploying is a separate action. To ask the AI to do it, specify the repository, branch or environment, and the allowed actions. See the [GitHub guide](GITHUB.md).
