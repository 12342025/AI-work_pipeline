# Architecture

总调度器通过七个阶段模块串联输入检查、资产规划、生成、审核和 Unity 验收。三个已有 Skill 作为执行能力被调用，不互相硬编码本机目录。

```mermaid
flowchart TD
 A[Reference Intake] --> B[Scene & Style Analysis]
 B --> C[Asset Specification]
 C --> D[Asset Naming]
 D --> E{Asset Type}
 E -->|General / Unity asset| U[unity-ai-asset-pipeline]
 E -->|Modular props / weapons| P[blender-modular-props]
 E -->|Character motion| H[character-video-animation]
 U --> R[User Review & Reference]
 P --> R
 H --> R
 R --> V[Unity Scene Validation]
 V --> Z[Archive accepted assets]
```
