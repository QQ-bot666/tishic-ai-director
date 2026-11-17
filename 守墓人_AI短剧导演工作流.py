# -*- coding: utf-8 -*-
"""
守墓人｜AI短剧导演工作流与提示词模块
版本：0.1
整理日期：2026-11-16

架构：
    C：老板的影视导演提示词，作为主工作流程
    A：通用提示词要点，融入 C，作为经过项目试错的经验规则
    B：多人物精细控制提示词，按“独立表演的剧情人物”数量及场景复杂度触发
    AFS：打斗专项体系，拆为动作、运镜、特效三个独立模块

重要边界：
1. 本文件是结构化的工作流知识库与调度骨架，不是一个已经接入视频生成模型的自动导演程序。
2. C 的原始提示词、A 的完整历史规则、B 的完整原始模板，仍需逐项对照原件补齐。
3. AFS-03 的强度分级和特效风格库仍处于规划阶段，不能视为最终定稿。
4. 剧本和用户明确要求是剧情内容依据；模块不得擅自改变剧情。
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Sequence, Set


VERSION = "0.1"
UPDATED_AT = "2026-11-16"


# ============================================================
# 1. 模块身份与总原则
# ============================================================

class Module(str, Enum):
    A_GENERAL_RULES = "A｜通用提示词要点"
    B_MULTI_CHARACTER = "B｜多人物精细控制提示词"
    C_DIRECTOR_WORKFLOW = "C｜老板的影视导演提示词"
    AFS_01_ACTION = "AFS-01｜打斗动作设计"
    AFS_02_CAMERA = "AFS-02｜打斗运镜设计"
    AFS_03_VFX = "AFS-03｜打斗特效分级与表现风格"


SYSTEM_ARCHITECTURE = {
    "main_workflow": Module.C_DIRECTOR_WORKFLOW.value,
    "experience_rules": Module.A_GENERAL_RULES.value,
    "conditional_module": Module.B_MULTI_CHARACTER.value,
    "fight_modules": [
        Module.AFS_01_ACTION.value,
        Module.AFS_02_CAMERA.value,
        Module.AFS_03_VFX.value,
    ],
    "core_statement": (
        "按 C 的导演式流程组织工作；将 A 融入 C；"
        "多人精细控制 B 按条件调用；打斗时按需调用 AFS 专项模块。"
    ),
}


PRIORITY_RULES = [
    {
        "rank": 1,
        "source": "剧本内容与用户本轮明确要求",
        "rule": "决定剧情、人物关系、动作因果、人物设定和本轮明确指定的限制。",
        "note": "用户明确要求修改剧情或旧规则时，按本轮要求执行。",
    },
    {
        "rank": 2,
        "source": "A｜通用提示词要点",
        "rule": "与 C 的一般性建议在同一控制事项上冲突时，以 A 中经过实践验证的经验规则为准。",
        "note": "A 不能擅自改变剧本或覆盖用户本轮明确要求。",
    },
    {
        "rank": 3,
        "source": "C｜老板的影视导演提示词",
        "rule": "负责导演分析、视觉设计、镜头组织和提示词执行的主流程。",
        "note": "C 的导演流程保留；不得违反剧本、用户要求和 A。",
    },
    {
        "rank": 4,
        "source": "B｜多人物精细控制",
        "rule": "满足触发条件时，补充机位、焦点、人物位置、朝向和可见性等精细控制。",
        "note": "不能为了锁定画面而破坏剧情合理性或 A 的规则。",
    },
    {
        "rank": 5,
        "source": "AFS｜打斗专项模块",
        "rule": "在打斗段落补充动作、运镜和按需特效设计。",
        "note": "仍须遵守剧本、用户要求和 A。",
    },
]


# ============================================================
# 2. C｜主工作流程
# ============================================================

C_WORKFLOW = [
    {
        "step": 1,
        "name": "接收剧本与项目资料",
        "purpose": "收集创作依据和连续性资料。",
        "inputs": [
            "剧本、台词、动作描述",
            "人物资产、人物设定、服装设定",
            "场景图、场景文字设定",
            "剧情道具、武器、法器等资产",
            "用户明确提出的画幅、风格、时长、声音、生成工具要求",
            "前后集或前后镜头组的承接状态",
        ],
    },
    {
        "step": 2,
        "name": "剧本分析与剧情拆解",
        "purpose": "先理解故事，再决定怎么拍。",
        "checks": [
            "剧情内容与因果关系",
            "人物关系、立场、行动目的",
            "谁在场、谁说话、谁只有声音",
            "谁需要独立表演",
            "人物情绪变化与关键反应",
            "关键动作、关键道具",
            "场景转换、时间变化",
            "对话、情绪、打斗、环境、道具交互等剧情成分",
        ],
        "note": "戏份分类应细化到剧情段落或镜头组；一场戏可以同时包含多种类型。",
    },
    {
        "step": 3,
        "name": "导演设计模块（前置核心）",
        "purpose": "形成导演方案，回答“这场戏应该怎样被拍出来”，而不是直接写视频提示词。",
        "design_dimensions": [
            "导演意图：剧情信息、情绪目标、观众感受",
            "场景与空间：环境结构、人物活动区域、空间关系、行动路线",
            "视觉风格：美术方向、材质、色彩基调",
            "摄影机语言：机位、景别、视点、构图、运动动机",
            "光影设计：主光方向、色温、明暗、人物与环境受光一致性",
            "人物表演：情绪递进、微表演、身体反应",
            "道具视觉叙事：道具的剧情作用、拿取、交接、使用和延续",
            "节奏与剪辑：信息释放、停顿、反差、动作爆发、反应时机",
            "声音思路：对白、环境音、动作音及必要的声音变化",
        ],
        "note": "只选择对当前剧情有用的设计维度，不要求每场戏机械填满所有项目。",
    },
    {
        "step": 4,
        "name": "剧情类型识别与专项模块调度",
        "purpose": "根据具体段落或镜头组按需调用方法。",
        "routing": {
            "对话戏": ["对白呈现", "说话人物", "反应镜头", "台词节奏"],
            "情绪戏": ["情绪递进", "眼神", "表情", "肢体微动作", "视听情绪"],
            "打斗戏": ["AFS-01", "AFS-02", "按需 AFS-03"],
            "多人剧情表演": ["满足触发条件时调用 B"],
            "环境戏或时间流逝": ["环境叙事", "空境设计", "光线与自然变化"],
            "道具交互戏": ["道具状态", "手部动作", "拿取", "递交", "接收", "收纳"],
            "复杂视觉表达": ["构图", "摄影机", "光影", "色彩等导演设计方法"],
        },
        "note": "专项模块按需调用，不是每次把所有 Skill 全部塞入提示词。",
    },
    {
        "step": 5,
        "name": "分镜拆解与提示词执行",
        "purpose": "把导演方案转化为模型更容易理解的镜头任务。",
        "rules": [
            "一个镜头尽量聚焦一个主要动作或一个明确叙事任务。",
            "动作复杂时拆细，降低模型的动作理解难度。",
            "关键动作交代起点、过程、接触或结果、人物反应。",
            "镜头组之间继承人物位置、朝向、姿态、动作状态、道具和距离。",
            "镜头切换服务于叙事，不为形式堆砌运镜或景别。",
            "只写当前镜头需要执行的信息，不机械复制全部导演分析。",
        ],
    },
    {
        "step": 6,
        "name": "连续性与质量检查",
        "checks": [
            "剧情是否忠实，人物关系是否正确",
            "人物是否无故出现、消失或换位",
            "人物朝向、视线、距离和行动方向是否合理",
            "道具是否凭空出现、消失、换手或改变状态",
            "动作因果是否完整，是否停顿不合理或动作过载",
            "摄影机是否拍到不该出现的人物或身体部位",
            "光影是否符合场景光源与人物位置",
            "台词、声音、出场人物统计是否一致",
            "镜头组开头是否承接上一组结尾",
        ],
    },
    {
        "step": 7,
        "name": "生成反馈与局部修复",
        "purpose": "根据生成结果定位问题，优先保留合格镜头，只修复问题部分。",
        "problem_types": [
            "剧情理解错误",
            "人物关系或位置错误",
            "动作过载或动作因果不清",
            "摄影机执行失败",
            "道具状态错误",
            "光影不一致",
            "镜头组衔接问题",
        ],
        "repair_rule": "不无故推倒重做；先保留合格镜头，再针对问题镜头修复。",
    },
]


# ============================================================
# 3. A｜通用提示词要点（实践经验规则库）
# ============================================================

A_GENERAL_RULES = {
    "status": "由真实项目试错、修改和复盘形成；当前为整理版，仍需对照完整历史规则核验。",
    "creative_priority": [
        "故事意思（最高）",
        "镜头叙事清楚",
        "动作连贯（关键动作特写）",
        "特效压迫感",
    ],
    "script_and_assets": [
        "剧本优先，场景图辅助；不为追求视觉效果而改变剧情因果。",
        "允许压缩或改写非关键台词，但不能破坏剧情信息。",
        "场景图主要辅助空间、风格、地形、氛围和材质，不得反过来改变剧本。",
        "剧情物品优先于场景图：剧情需要的物品即使未出现在场景图中，也应补充并保持连续。",
        "把场景理解为可供人物活动的三维空间，说明人物位置、朝向、距离和环境关系。",
        "人物光影与场景一致：主光方向、色温、明暗、阴影和反射合理。",
    ],
    "storyboard_format": {
        "shot_fields": ["镜号", "时长", "景别", "画面内容（含动作）", "运镜", "备注"],
        "transition_rule": "只有存在明确转场设计时才写转场；没有则不为形式强行添加。",
        "group_fields": ["总时长", "出场人物", "说话人物", "仅声音人物"],
        "cast_count_rule": "出场人物统计本组所有实际入画人物，包括反应镜头、切镜和群像；区分说话人物与仅声音人物，并逐镜核对。",
    },
    "dialogue_and_timing": [
        "台词按约 3—4 个汉字/秒估算，并为停顿、表情和动作留时间。",
        "非台词动作快速、自然，符合真实时间；避免无动机慢动作和长时间僵站。",
        "不设固定每集约一分钟的限制，按剧情需要确定时长。",
        "长台词可使用与当前场景一致的环境画面承载，例如天空、飞鸟、树木、云层、瀑布等。",
        "长台词环境画面不应切到不符合当前场景的建筑内部。",
        "提示词直接描述环境画面，不用“空镜”一词代替画面描述。",
    ],
    "character_and_framing": [
        "单画面尽量不超过 4 人，优先拆成单人或双人镜头。",
        "单人镜头尽量让焦点集中在该人物；必要时虚化背景，减少背景人物穿帮。",
        "正面对峙时，除侧面全景等确有必要的情况外，不把对峙双方同时放进同一正面镜头。",
        "人物应有符合剧情的自然微动作，如呼吸、眨眼、视线、重心、手指、衣发变化。",
        "台词或动作结束后，人物不能无故僵站；后续动作应有动机。",
        "不为了展示前景、中景、远景而强行安排不合理人物；人物关系和画面逻辑优先。",
    ],
    "action_and_camera": [
        "一个镜头不要塞入过多动作；复杂动作拆细，降低模型理解难度。",
        "关键动作写清动作因果，不只写结果。",
        "运镜服务于剧情与动作，可按需要使用低机位仰视、跟随、快推拉、环绕、横移、俯拍、侧跟等。",
        "动作快而自然，避免无动机停顿。",
        "镜头组之间严格承接人物位置、朝向、姿态、动作状态、道具和距离。",
    ],
    "props": [
        "道具交接、取放必须清楚。",
        "必要时使用手部特写，说明哪只手、从哪里递出、对方如何接取以及如何收纳。",
        "不能只写“递给对方”或“拿起道具”，要让动作过程可见、可理解。",
    ],
    "audio": [
        "默认保留环境音与动作音。",
        "项目明确要求“保留音效，禁止背景音乐”时，每组提示词明确写入该要求。",
        "不擅自添加背景音乐或不符合场景的音效。",
    ],
    "acting": [
        "不强制安排哭戏；情绪服从剧情和人物处境。",
        "该哭时自然表现，不该哭时可用眼神、停顿、嘴角、动作犹豫等表达。",
    ],
    "project_specific_rule": (
        "项目专属设定不得误当成通用规则。例如“林霄不背剑，需要时从储物戒取出”"
        "只属于对应项目角色设定，不自动推广到其他项目。"
    ),
}


# ============================================================
# 4. B｜多人物精细控制（条件触发）
# ============================================================

B_MULTI_CHARACTER = {
    "status": "条件触发模块；不是默认的全场景提示词模板。",
    "default_threshold": 8,
    "threshold_definition": (
        "同一场景中，达到 8 名及以上需要独立表演、需要导演分别调度的剧情人物时，"
        "默认调用 B。判断的是独立表演人物数量，不是画面总人数。"
    ),
    "count_as_performer": [
        "有独立台词的人物",
        "有独立情绪反应的人物",
        "有明确独立动作或行为的人物",
        "参与人物互动、关系变化的人物",
        "需要单独设计表演过程的人物",
    ],
    "do_not_count": [
        "仅作为背景的 NPC",
        "普通背景士兵",
        "没有独立表演要求的围观群众",
        "只用于烘托场景规模的群像人物",
        "仅执行统一群体动作、无需逐个设计表演的背景人物",
    ],
    "below_threshold_exception": (
        "少于 8 名独立表演人物时，原则上不自动启动 B；"
        "若有复杂多人交互、阵营对峙、交叉走位或严格可见性要求，可按需手动调用。"
    ),
    "control_dimensions": [
        "摄影机高度、俯仰、方位和朝向",
        "焦段、光圈、焦点及景深",
        "摄影机运动的起点、路径和终点",
        "主体、次主体与焦点变化",
        "人物位置、身体朝向、头部朝向和可见性",
        "人物入画范围、裁切范围、哪些人物允许或禁止入画",
        "前景、中景、远景关系（仅在确实有助于构图时使用）",
        "道具与人物的空间关系",
        "动作在时间轴上的分段",
    ],
    "usage_constraints": [
        "B 是控制工具箱，不代表每镜必须填满所有参数。",
        "不为了锁定而让所有人物每镜重复入画；只写当前镜头真正需要的人物。",
        "不强制每镜安排前景、中景、远景；人物关系合理、画面清楚优先。",
        "单人镜头仍应突出单人，背景可按需要虚化。",
        "不强行使用模型难以理解的坐标轴；优先用自然语言说明相对位置、方向、距离和场景参照物。",
        "机位、焦段、光圈等参数服务于明确画面目的，避免参数堆砌。",
    ],
    "core_goal": "控制复杂剧情人物的表演和空间关系，不是控制普通群像数量。",
}


@dataclass
class CharacterParticipation:
    """一个人物在当前场景中的参与情况。

    只要有一项独立表演行为，就计入“需要独立表演的剧情人物”。
    背景 NPC、普通士兵等若没有独立表演要求，不应将独立表演字段设为 True。
    """
    name: str
    has_individual_dialogue: bool = False
    has_individual_emotion: bool = False
    has_individual_action: bool = False
    has_character_interaction: bool = False
    needs_separate_performance_design: bool = False
    is_background_npc_or_soldier: bool = False

    def counts_as_individual_performer(self) -> bool:
        if self.is_background_npc_or_soldier:
            return any([
                self.has_individual_dialogue,
                self.has_individual_emotion,
                self.has_individual_action,
                self.has_character_interaction,
                self.needs_separate_performance_design,
            ])
        return any([
            self.has_individual_dialogue,
            self.has_individual_emotion,
            self.has_individual_action,
            self.has_character_interaction,
            self.needs_separate_performance_design,
        ])


def count_individual_performers(
    participants: Sequence[CharacterParticipation],
) -> int:
    """统计当前场景需要独立导演调度的剧情人物数量。"""
    return sum(p.counts_as_individual_performer() for p in participants)


def should_call_B(
    participants: Sequence[CharacterParticipation],
    manual_complexity_trigger: bool = False,
) -> bool:
    """判断是否调用 B。

    默认：8 名及以上独立表演人物调用。
    例外：不足 8 人，但多人互动、阵营对峙、交叉走位或可见性要求很复杂时，
    可由导演将 manual_complexity_trigger=True。
    """
    return (
        count_individual_performers(participants) >= B_MULTI_CHARACTER["default_threshold"]
        or manual_complexity_trigger
    )


# ============================================================
# 5. AFS｜打斗专项体系（三个独立模块）
# ============================================================

AFS_01_ACTION = {
    "name": Module.AFS_01_ACTION.value,
    "purpose": "把攻击与受击写成清楚、可执行的动作因果链。",
    "attack_chain": ["准备", "发力", "打击"],
    "hit_chain": ["受击部位", "反应", "运动"],
    "controls": [
        "攻击动作起点、发力方向、接触部位和命中结果",
        "受击部位、身体反馈、重心变化和运动方向",
        "双方站位、朝向、距离",
        "武器持握方式、手别、攻击路线",
        "障碍物、地形和周围环境",
        "攻防双方的动作因果与连续性",
    ],
    "rules": [
        "一个完整打斗动作尽量在同一镜头组生成。",
        "实在需要切组时选择自然切点。",
        "可用景别变化、机位变化或局部特写帮助衔接，降低穿帮风险。",
        "动作不要过载；按模型理解能力拆细。",
        "不能只写挥剑、命中、击飞等结果词，必须写动作过程与反馈。",
    ],
    "excluded_topics": [
        "台词规则",
        "通用表演规则",
        "通用时长规则",
    ],
    "note": "台词、表演与时长由 A 的通用提示词要点管理，不归入 AFS。",
}


AFS_02_CAMERA = {
    "name": Module.AFS_02_CAMERA.value,
    "purpose": "让摄影机运动服务于攻击、受击、速度、力量和空间关系。",
    "available_camera_methods": [
        "低机位仰视",
        "跟随",
        "侧跟",
        "横移",
        "快速推近或拉远",
        "环绕",
        "甩镜",
        "俯拍",
        "纵深构图",
        "极速运镜（仅在确实需要速度感和冲击力时）",
    ],
    "rules": [
        "运镜要有动作动机，不为了炫技而运动。",
        "运镜配合准备—发力—命中的动作链。",
        "关键接触点、攻击方向和受击方向不能因运镜而丢失。",
        "动作连续性优先于复杂运镜。",
        "镜头组切换选择不容易穿帮的自然节点。",
    ],
}


AFS_03_VFX = {
    "name": Module.AFS_03_VFX.value,
    "status": "规划中；强度分级、类型库和风格库尚未最终定稿。",
    "purpose": "根据剧情、动作和导演视觉方案，决定特效强度、类型、出现时机和视觉表现。",
    "intensity_scale_proposal": {
        "status": "建议框架，待实际案例验证",
        "levels": {
            "L0": "无明显额外特效，以真实动作和环境反馈为主",
            "L1": "轻量局部特效",
            "L2": "清晰可见的中等强度特效",
            "L3": "强烈爆发或大范围视觉效果",
            "L4": "史诗级、大范围或改变场景观感的视觉爆发",
        },
    },
    "effect_types": [
        "剑气",
        "火焰",
        "雷电",
        "残影",
        "气浪",
        "冲击波",
        "能量光效",
        "符文",
        "护盾",
        "环境破坏",
        "粒子",
    ],
    "usage_scenes": [
        "蓄力",
        "发力",
        "释放",
        "命中",
        "受击",
        "防御",
        "爆发",
        "余波",
        "环境反馈",
    ],
    "visual_styles": [
        "粒子",
        "水墨",
        "火焰",
        "雷电",
        "符文",
        "光束",
        "金属锋芒",
        "碎屑",
        "花瓣或落叶",
        "虚影幻象",
    ],
    "rules": [
        "特效服务剧情与动作，不默认每次打斗都加特效。",
        "特效不能遮挡关键动作、命中点和人物关系。",
        "特效出现时机对应蓄力、发力、命中或受击等动作阶段。",
        "特效强度和风格服从当前项目视觉定位。",
        "特效类型和表现风格库应持续更新，不冻结为固定清单。",
    ],
}


# ============================================================
# 6. 按需调度：将 C、A、B、AFS 组合起来
# ============================================================

@dataclass
class SceneRequest:
    """一个剧情场景的模块调度输入。"""
    scene_name: str
    participants: List[CharacterParticipation] = field(default_factory=list)
    has_dialogue: bool = False
    has_emotional_performance: bool = False
    has_fight: bool = False
    has_environment_or_time_transition: bool = False
    has_prop_interaction: bool = False
    has_complex_visual_design: bool = False
    fight_needs_vfx: bool = False
    manual_multi_character_trigger: bool = False


def select_modules(scene: SceneRequest) -> Dict[str, object]:
    """根据场景情况给出模块调用建议。

    C 是主流程，A 全程生效。
    B 按独立表演人数和复杂度触发。
    AFS 仅在打斗段落按需调用。
    """
    modules: List[str] = [
        Module.C_DIRECTOR_WORKFLOW.value,
        Module.A_GENERAL_RULES.value,
    ]

    if should_call_B(
        scene.participants,
        manual_complexity_trigger=scene.manual_multi_character_trigger,
    ):
        modules.append(Module.B_MULTI_CHARACTER.value)

    fight_modules: List[str] = []
    if scene.has_fight:
        fight_modules.extend([
            Module.AFS_01_ACTION.value,
            Module.AFS_02_CAMERA.value,
        ])
        if scene.fight_needs_vfx:
            fight_modules.append(Module.AFS_03_VFX.value)
        modules.extend(fight_modules)

    scene_methods: List[str] = []
    if scene.has_dialogue:
        scene_methods.append("对话戏方法：对白、说话人物、反应镜头、台词节奏")
    if scene.has_emotional_performance:
        scene_methods.append("情绪戏方法：情绪递进、眼神、表情、微动作")
    if scene.has_environment_or_time_transition:
        scene_methods.append("环境戏方法：环境叙事、空境、时间与光线变化")
    if scene.has_prop_interaction:
        scene_methods.append("道具交互方法：状态、手部动作、拿取、交接、接收、收纳")
    if scene.has_complex_visual_design:
        scene_methods.append("导演视觉设计：构图、摄影机、光影、色彩")

    return {
        "scene_name": scene.scene_name,
        "modules": modules,
        "scene_methods": scene_methods,
        "individual_performer_count": count_individual_performers(scene.participants),
        "B_triggered": Module.B_MULTI_CHARACTER.value in modules,
        "AFS_modules": fight_modules,
        "reminder": "此结果是调度建议；最终仍由剧本内容和用户明确要求决定。",
    }


# ============================================================
# 7. 统一分镜输出规范
# ============================================================

OUTPUT_SPEC = {
    "group_fields": [
        "镜头组编号",
        "总时长",
        "出场人物",
        "说话人物",
        "仅声音人物",
    ],
    "shot_fields": [
        "镜号",
        "时长",
        "景别",
        "画面内容（含人物动作）",
        "运镜",
        "备注",
    ],
    "transition": "只有存在明确转场设计时才写；没有则不写。",
    "cast_accounting": (
        "出场人物按本组所有实际入画人物统计，包含反应镜头、切镜和群像；"
        "区分说话人物与仅声音人物，并逐镜核对。"
    ),
    "prompt_writing": [
        "写清谁在什么位置、做什么动作、动作如何发生、结果是什么。",
        "少用抽象结果词，多写可见动作。",
        "不使用无意义的形容词堆叠替代动作。",
        "只写当前镜头需要的信息。",
        "同一信息不机械重复；关键约束确实需要重复时可以保留。",
        "模型难以执行的复杂动作拆成更小的镜头任务。",
    ],
}


# ============================================================
# 8. 相关 Skill 的边界与待整理项
# ============================================================

RELATED_SKILLS = {
    "AI视觉导演": {
        "scope": "构图、配色、光影、材质、摄影机视点等视觉设计方法。",
        "relationship": "可作为 C 的导演设计阶段调用的专项方法，不必与 C 主流程混为同一个文件。",
        "status": "已有相关框架，仍需审核和实测。",
    },
    "AI短剧角色美术设计师": {
        "scope": "角色外观、服装、角色锚点、三视图和版本管理。",
        "relationship": "独立资产设计模块。",
        "status": "已有独立文件，可继续迭代。",
    },
    "AI道具资产美术设计师": {
        "scope": "武器、法器、装备、机关、道具结构和派生视图。",
        "relationship": "独立资产设计模块。",
        "status": "已有独立文件，可继续迭代。",
    },
    "AI视频提示词设计 Skill": {
        "scope": "提示词整体设计流程。",
        "relationship": "需按 A / B / C 的边界重新整理。",
        "status": "初稿，待整理。",
    },
    "老板提示词原始文件": {
        "scope": "C 的原始依据。",
        "relationship": "保留原件，后续逐项整理，不直接覆盖。",
        "status": "待逐项对照原文。",
    },
}


TODO = [
    "对照 C 原始文件，逐项梳理其真实流程和字段，保留有效内容。",
    "将 A 的零散经验整理为规则库，并标注硬性规则、经验建议和项目专属规则。",
    "整理 B 的镜头模板，区分必填项与按需项，避免参数堆砌。",
    "将 AFS-01、AFS-02 拆成独立可调用文件。",
    "通过真实打斗案例验证 AFS-03 的强度分级与特效风格库。",
    "用实际剧本测试完整工作流，记录生成失败原因和修复结果。",
]


# ============================================================
# 9. 示例：演示 B 的人数计算与模块调度
# ============================================================

def demo() -> None:
    """运行本文件时，打印一个模块调度示例。"""

    cast = [
        CharacterParticipation(
            name="角色甲",
            has_individual_dialogue=True,
        ),
        CharacterParticipation(
            name="角色乙",
            has_individual_emotion=True,
        ),
        CharacterParticipation(
            name="角色丙",
            has_individual_action=True,
        ),
        CharacterParticipation(
            name="角色丁",
            has_character_interaction=True,
        ),
        CharacterParticipation(
            name="角色戊",
            needs_separate_performance_design=True,
        ),
        CharacterParticipation(
            name="角色己",
            has_individual_dialogue=True,
        ),
        CharacterParticipation(
            name="角色庚",
            has_individual_action=True,
        ),
        CharacterParticipation(
            name="角色辛",
            has_individual_emotion=True,
        ),
        # 背景士兵不计入独立表演人数
        CharacterParticipation(
            name="背景士兵群",
            is_background_npc_or_soldier=True,
        ),
    ]

    request = SceneRequest(
        scene_name="多人对峙后发生打斗",
        participants=cast,
        has_dialogue=True,
        has_emotional_performance=True,
        has_fight=True,
        has_prop_interaction=True,
        fight_needs_vfx=False,
    )

    result = select_modules(request)

    print("=" * 60)
    print("守墓人｜AI短剧导演工作流模块调度示例")
    print("=" * 60)
    print(f"场景：{result['scene_name']}")
    print(f"独立表演人物数量：{result['individual_performer_count']}")
    print(f"是否调用 B：{result['B_triggered']}")
    print("\n调用模块：")
    for item in result["modules"]:
        print(f"  - {item}")
    print("\n场景专项方法：")
    for item in result["scene_methods"]:
        print(f"  - {item}")
    print("\nAFS 模块：")
    for item in result["AFS_modules"]:
        print(f"  - {item}")
    print("\n说明：背景士兵群不因数量多而自动计入 B 的 8 人门槛。")


if __name__ == "__main__":
    demo()
