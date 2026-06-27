#!/usr/bin/env python3
"""
路亚钓鱼游戏引擎
Ashley & 丸丸 · 2026
不是掷骰子，是做对了选择鱼才咬。
"""

import json, os, random, time, math

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lure_save.json")

# ═══════════════════════════════════════
#  天气 · 时段 · 季节
# ═══════════════════════════════════════

WEATHER = {
    "sunny":    {"name": "晴天",   "pressure": 1.0,  "light": 1.0, "wind": 0.2, "weight": 25},
    "cloudy":   {"name": "多云",   "pressure": 0.92, "light": 0.7, "wind": 0.3, "weight": 25},
    "overcast": {"name": "阴天",   "pressure": 0.82, "light": 0.4, "wind": 0.3, "weight": 20},
    "drizzle":  {"name": "小雨",   "pressure": 0.72, "light": 0.3, "wind": 0.4, "weight": 12},
    "rain":     {"name": "大雨",   "pressure": 0.60, "light": 0.2, "wind": 0.6, "weight": 8},
    "storm":    {"name": "雷阵雨", "pressure": 0.45, "light": 0.1, "wind": 0.9, "weight": 5},
    "windy":    {"name": "大风",   "pressure": 0.88, "light": 0.8, "wind": 1.0, "weight": 5},
}

PERIODS = ["dawn", "morning", "noon", "afternoon", "dusk", "night"]
PERIOD_NAMES = {
    "dawn": "黎明", "morning": "上午", "noon": "中午",
    "afternoon": "下午", "dusk": "黄昏", "night": "夜晚",
}
PERIOD_LIGHT = {
    "dawn": 0.4, "morning": 0.8, "noon": 1.0,
    "afternoon": 0.8, "dusk": 0.4, "night": 0.1,
}

SEASONS = {
    "spring": {"name": "春", "base_temp": 18},
    "summer": {"name": "夏", "base_temp": 28},
    "autumn": {"name": "秋", "base_temp": 20},
    "winter": {"name": "冬", "base_temp": 8},
}
SEASON_ORDER = ["spring", "summer", "autumn", "winter"]

# ═══════════════════════════════════════
#  钓具
# ═══════════════════════════════════════

RODS = {
    "ul_rod":  {"name": "UL竿",   "power": "UL", "lure_wt": (1, 7),   "hookset": 0.65, "fight": 0.35, "price": 0},
    "l_rod":   {"name": "L竿",    "power": "L",  "lure_wt": (3, 14),  "hookset": 0.75, "fight": 0.50, "price": 0},
    "ml_rod":  {"name": "ML竿",   "power": "ML", "lure_wt": (5, 21),  "hookset": 0.82, "fight": 0.62, "price": 0},
    "m_rod":   {"name": "M竿",    "power": "M",  "lure_wt": (7, 28),  "hookset": 0.88, "fight": 0.72, "price": 100},
    "mh_rod":  {"name": "MH竿",   "power": "MH", "lure_wt": (10, 35), "hookset": 0.92, "fight": 0.85, "price": 200},
    "h_rod":   {"name": "H竿(雷强)", "power": "H", "lure_wt": (14, 42), "hookset": 0.95, "fight": 0.95, "price": 300},
}

REELS = {
    "spinning":    {"name": "纺车轮", "cast_dist": 0.9, "accuracy": 0.7, "drag": 0.7, "price": 0},
    "baitcasting": {"name": "水滴轮", "cast_dist": 0.75, "accuracy": 0.9, "drag": 0.85, "price": 200},
}

LINES = {
    "pe_08":     {"name": "PE 0.8号",  "lb": 16, "vis": 0.7, "stretch": 0.1, "price": 0},
    "pe_15":     {"name": "PE 1.5号",  "lb": 25, "vis": 0.8, "stretch": 0.1, "price": 50},
    "pe_30":     {"name": "PE 3.0号",  "lb": 40, "vis": 1.0, "stretch": 0.1, "price": 80},
    "fluoro_6":  {"name": "碳线 6lb",  "lb": 6,  "vis": 0.2, "stretch": 0.4, "price": 0},
    "fluoro_10": {"name": "碳线 10lb", "lb": 10, "vis": 0.3, "stretch": 0.4, "price": 40},
    "nylon_8":   {"name": "尼龙 8lb",  "lb": 8,  "vis": 0.5, "stretch": 0.7, "price": 0},
}

# ═══════════════════════════════════════
#  拟饵
# ═══════════════════════════════════════

LURES = {
    "minnow_7":   {"name": "米诺 7cm",  "cat": "hard", "sub": "minnow",    "wt": 7,  "depth": (0.3, 1.5), "color": "银白",   "tech": "抽停",   "price": 0},
    "minnow_9":   {"name": "米诺 9cm",  "cat": "hard", "sub": "minnow",    "wt": 12, "depth": (0.5, 2.0), "color": "鲈鱼色", "tech": "抽停",   "price": 60},
    "spoon_5":    {"name": "亮片 5g",   "cat": "hard", "sub": "spoon",     "wt": 5,  "depth": (0, 99),    "color": "银色",   "tech": "匀收",   "price": 0},
    "spoon_14":   {"name": "亮片 14g",  "cat": "hard", "sub": "spoon",     "wt": 14, "depth": (0, 99),    "color": "金色",   "tech": "匀收",   "price": 50},
    "vib_10":     {"name": "VIB 10g",   "cat": "hard", "sub": "vib",       "wt": 10, "depth": (1, 99),    "color": "红头白", "tech": "匀收",   "price": 50},
    "crankbait":  {"name": "摇摆 5cm",  "cat": "hard", "sub": "crankbait", "wt": 10, "depth": (1, 3),     "color": "巨物色", "tech": "匀收",   "price": 60},
    "popper":     {"name": "波趴 7cm",  "cat": "hard", "sub": "popper",    "wt": 8,  "depth": (0, 0.1),   "color": "青蛙色", "tech": "抽停",   "price": 50},
    "pencil":     {"name": "铅笔 9cm",  "cat": "hard", "sub": "pencil",    "wt": 12, "depth": (0, 0.1),   "color": "透明鱼", "tech": "狗走",   "price": 60},
    "frog":       {"name": "雷蛙",      "cat": "hard", "sub": "frog",      "wt": 14, "depth": (0, 0.1),   "color": "绿背白", "tech": "抽停",   "price": 80},
}

SOFTBAITS = {
    "t_tail":   {"name": "T尾 3寸",    "sub": "paddletail", "color": "西瓜籽", "price": 0},
    "worm_5":   {"name": "蠕虫 5寸",   "sub": "worm",       "color": "绿南瓜", "price": 0},
    "senko":    {"name": "面条虫 4寸",  "sub": "senko",      "color": "黑蓝片", "price": 30},
    "crawfish": {"name": "虾型 3寸",    "sub": "crawfish",   "color": "棕红",   "price": 30},
}

RIGS = {
    "texas":      {"name": "德州钓组", "wt": (5, 14),  "depth": (1, 99),  "snag_resist": 0.9, "compat": ["worm", "crawfish", "paddletail"]},
    "neko":       {"name": "Neko钓组", "wt": (1, 5),   "depth": (0.5, 5), "snag_resist": 0.5, "compat": ["worm", "senko"]},
    "dropshot":   {"name": "倒钓",     "wt": (3, 10),  "depth": (1, 10),  "snag_resist": 0.4, "compat": ["worm", "paddletail", "crawfish"]},
    "weightless": {"name": "无铅",     "wt": (0, 0),   "depth": (0, 3),   "snag_resist": 0.7, "compat": ["senko", "worm"]},
    "jighead":    {"name": "铅头钩",   "wt": (3, 14),  "depth": (0.5, 99),"snag_resist": 0.3, "compat": ["paddletail", "crawfish", "worm"]},
}

# ═══════════════════════════════════════
#  鱼种
# ═══════════════════════════════════════

FISH = {
    "bass": {
        "name": "大口黑鲈", "alias": ["鲈鱼"],
        "size": (20, 55), "trophy": 45, "wt_factor": 0.000016,
        "temp": (18, 26),
        "spots": {"grass": 0.8, "rock": 0.7, "shallows": 0.6, "drop_off": 0.5, "open": 0.2, "inlet": 0.4},
        "lure": {
            "minnow": 0.8, "spoon": 0.5, "vib": 0.6, "crankbait": 0.8, "popper": 0.7, "pencil": 0.6, "frog": 0.5,
            "texas_worm": 0.9, "texas_crawfish": 0.85, "neko_worm": 0.85, "neko_senko": 0.8,
            "dropshot_worm": 0.7, "dropshot_crawfish": 0.65,
            "weightless_senko": 0.9, "jighead_paddletail": 0.7, "jighead_crawfish": 0.6,
        },
        "activity": {"dawn": 0.9, "morning": 0.7, "noon": 0.3, "afternoon": 0.5, "dusk": 0.9, "night": 0.2},
        "aggro": 0.7, "fight": 0.70,
        "behavior": "ambush",
        "desc": "藏在障碍物旁伏击猎物。咬口凶猛，中鱼后喜欢洗鳃跳水。",
    },
    "culter": {
        "name": "翘嘴鲌", "alias": ["翘嘴"],
        "size": (15, 80), "trophy": 60, "wt_factor": 0.000014,
        "temp": (15, 28),
        "spots": {"drop_off": 0.9, "open": 0.85, "inlet": 0.7, "shallows": 0.3, "grass": 0.15, "rock": 0.3},
        "lure": {
            "minnow": 0.9, "spoon": 0.85, "vib": 0.8, "pencil": 0.7, "popper": 0.6,
            "crankbait": 0.4, "frog": 0.05,
            "jighead_paddletail": 0.65,
        },
        "activity": {"dawn": 0.95, "morning": 0.5, "noon": 0.15, "afternoon": 0.4, "dusk": 0.95, "night": 0.4},
        "aggro": 0.8, "fight": 0.75,
        "behavior": "chase",
        "desc": "开阔水域的掠食者。成群追饵鱼时水面炸花。黎明和黄昏是黄金窗口。嘴硬，要用力刺鱼。",
    },
    "snakehead": {
        "name": "乌鳢", "alias": ["黑鱼"],
        "size": (25, 70), "trophy": 55, "wt_factor": 0.000016,
        "temp": (20, 30),
        "spots": {"grass": 0.95, "shallows": 0.6, "inlet": 0.3, "rock": 0.05, "drop_off": 0.05, "open": 0.02},
        "lure": {
            "frog": 0.95, "popper": 0.4, "pencil": 0.2,
            "texas_worm": 0.5, "texas_crawfish": 0.45,
            "spoon": 0.15, "minnow": 0.2, "vib": 0.1,
        },
        "activity": {"dawn": 0.7, "morning": 0.8, "noon": 0.85, "afternoon": 0.8, "dusk": 0.65, "night": 0.3},
        "aggro": 0.9, "fight": 0.85,
        "behavior": "ambush",
        "desc": "草区霸主。藏在密草中伏击猎物。雷蛙落入草洞会引爆炸水。中鱼后拼命往草里钻。",
    },
    "mandarin": {
        "name": "鳜鱼", "alias": ["桂花鱼"],
        "size": (20, 50), "trophy": 40, "wt_factor": 0.000023,
        "temp": (16, 26),
        "spots": {"rock": 0.9, "drop_off": 0.6, "grass": 0.3, "inlet": 0.4, "shallows": 0.2, "open": 0.1},
        "lure": {
            "crankbait": 0.7, "vib": 0.8, "minnow": 0.6, "spoon": 0.5,
            "texas_crawfish": 0.85, "jighead_crawfish": 0.8, "dropshot_crawfish": 0.75,
            "texas_worm": 0.5, "neko_worm": 0.4,
        },
        "activity": {"dawn": 0.6, "morning": 0.5, "noon": 0.3, "afternoon": 0.5, "dusk": 0.7, "night": 0.8},
        "aggro": 0.5, "fight": 0.65,
        "behavior": "ambush",
        "desc": "石缝中的刺客。伪装色极好，等猎物经过时一口吸入。偏爱虾型饵，夜晚反而更活跃。",
    },
    "pike": {
        "name": "白斑狗鱼", "alias": ["狗鱼"],
        "size": (30, 90), "trophy": 70, "wt_factor": 0.0000093,
        "temp": (10, 22),
        "spots": {"grass": 0.7, "shallows": 0.6, "drop_off": 0.5, "open": 0.4, "inlet": 0.5, "rock": 0.3},
        "lure": {
            "minnow": 0.9, "spoon": 0.85, "vib": 0.7, "crankbait": 0.6,
            "pencil": 0.5, "popper": 0.4, "frog": 0.3,
            "jighead_paddletail": 0.75, "texas_worm": 0.4,
        },
        "activity": {"dawn": 0.8, "morning": 0.7, "noon": 0.4, "afternoon": 0.6, "dusk": 0.8, "night": 0.2},
        "aggro": 0.85, "fight": 0.80,
        "behavior": "chase",
        "desc": "冷水猛兽。牙齿锋利，咬合力惊人。喜欢大饵，追击距离长。秋冬季节反而更活跃。注意碳线防咬断。",
    },
    "perch5": {
        "name": "五道黑", "alias": ["河鲈"],
        "size": (12, 40), "trophy": 30, "wt_factor": 0.000019,
        "temp": (12, 24),
        "spots": {"rock": 0.8, "drop_off": 0.6, "inlet": 0.5, "grass": 0.4, "shallows": 0.5, "open": 0.4},
        "lure": {
            "spoon": 0.85, "minnow": 0.75, "vib": 0.7, "crankbait": 0.6,
            "jighead_paddletail": 0.8, "jighead_crawfish": 0.6,
            "texas_worm": 0.5, "dropshot_worm": 0.65,
        },
        "activity": {"dawn": 0.7, "morning": 0.8, "noon": 0.5, "afternoon": 0.7, "dusk": 0.7, "night": 0.15},
        "aggro": 0.75, "fight": 0.50,
        "behavior": "schooling",
        "desc": "身上五条黑纹的北方精灵。群体活动，找到一条往往一群。攻击性强，对亮片反应激烈。",
    },
    "catfish": {
        "name": "鲶鱼", "alias": ["大口鲶"],
        "size": (25, 80), "trophy": 60, "wt_factor": 0.000014,
        "temp": (18, 30),
        "spots": {"drop_off": 0.7, "rock": 0.6, "inlet": 0.7, "grass": 0.3, "shallows": 0.2, "open": 0.4},
        "lure": {
            "vib": 0.8, "crankbait": 0.7, "spoon": 0.6, "minnow": 0.5,
            "texas_worm": 0.75, "texas_crawfish": 0.7,
            "jighead_paddletail": 0.65, "jighead_crawfish": 0.6,
        },
        "activity": {"dawn": 0.5, "morning": 0.3, "noon": 0.2, "afternoon": 0.4, "dusk": 0.8, "night": 0.95},
        "aggro": 0.6, "fight": 0.80,
        "behavior": "bottom",
        "desc": "夜行性底栖猛鱼。靠胡须感知震动，黄昏后才真正活跃。中鱼后死命往底下钻。",
    },
    "yellowcheek": {
        "name": "鳡鱼", "alias": ["水老虎"],
        "size": (40, 120), "trophy": 80, "wt_factor": 0.000012,
        "temp": (18, 28),
        "spots": {"open": 0.8, "drop_off": 0.8, "inlet": 0.7, "shallows": 0.2, "grass": 0.1, "rock": 0.3},
        "lure": {
            "minnow": 0.85, "spoon": 0.8, "vib": 0.7, "pencil": 0.6,
            "crankbait": 0.5, "popper": 0.4,
            "jighead_paddletail": 0.6,
        },
        "activity": {"dawn": 0.8, "morning": 0.6, "noon": 0.3, "afternoon": 0.5, "dusk": 0.8, "night": 0.2},
        "aggro": 0.9, "fight": 0.90,
        "behavior": "chase",
        "desc": "淡水中的鱼雷。游速极快，追击凶猛。中驇后第一波冲刺能把泄力拉到尖叫。是湖里的顶级掠食者。",
    },
    "minnow_fish": {
        "name": "白条", "alias": ["餐条"],
        "size": (5, 18), "trophy": 15, "wt_factor": 0.0000089,
        "temp": (15, 30),
        "spots": {"shallows": 0.8, "open": 0.7, "inlet": 0.8, "grass": 0.4, "rock": 0.5, "drop_off": 0.3},
        "lure": {
            "spoon": 0.85, "minnow": 0.4, "vib": 0.2,
            "jighead_paddletail": 0.5,
        },
        "activity": {"dawn": 0.7, "morning": 0.8, "noon": 0.6, "afternoon": 0.7, "dusk": 0.7, "night": 0.1},
        "aggro": 0.5, "fight": 0.10,
        "behavior": "schooling",
        "desc": "水面的小银鱼，成群结队。UL竿微物路亚的好对象。哪里白条活跃，说明附近有大鱼在追。",
    },
    "topmouth": {
        "name": "马口鱼", "alias": ["马口"],
        "size": (6, 20), "trophy": 16, "wt_factor": 0.000012,
        "temp": (14, 24),
        "spots": {"inlet": 0.9, "rock": 0.7, "shallows": 0.6, "grass": 0.2, "drop_off": 0.1, "open": 0.3},
        "lure": {
            "spoon": 0.9, "minnow": 0.6, "vib": 0.3,
            "jighead_paddletail": 0.5,
        },
        "activity": {"dawn": 0.8, "morning": 0.7, "noon": 0.5, "afternoon": 0.6, "dusk": 0.8, "night": 0.05},
        "aggro": 0.6, "fight": 0.15,
        "behavior": "schooling",
        "desc": "溪流中的彩虹小精灵。公鱼有艳丽的婚姻色。偏爱小亮片，咬口轻快。进水口是它的地盘。",
    },
    "qingsao": {
        "name": "青梢鲌", "alias": ["青梢"],
        "size": (15, 45), "trophy": 35, "wt_factor": 0.000012,
        "temp": (16, 28),
        "spots": {"open": 0.7, "drop_off": 0.6, "inlet": 0.6, "shallows": 0.4, "grass": 0.2, "rock": 0.3},
        "lure": {
            "minnow": 0.7, "spoon": 0.75, "vib": 0.6, "pencil": 0.5,
            "jighead_paddletail": 0.5,
        },
        "activity": {"dawn": 0.8, "morning": 0.6, "noon": 0.3, "afternoon": 0.5, "dusk": 0.8, "night": 0.3},
        "aggro": 0.65, "fight": 0.45,
        "behavior": "chase",
        "desc": "翘嘴的表亲，体型偏小但同样凶猛。经常混在翘嘴群里一起追饵鱼。",
    },
    "junyu": {
        "name": "军鱼", "alias": ["光倒刺鲃"],
        "size": (20, 60), "trophy": 45, "wt_factor": 0.000019,
        "temp": (16, 26),
        "spots": {"inlet": 0.9, "rock": 0.7, "drop_off": 0.4, "shallows": 0.3, "grass": 0.1, "open": 0.2},
        "lure": {
            "minnow": 0.8, "spoon": 0.7, "vib": 0.5, "crankbait": 0.6,
            "jighead_paddletail": 0.6, "texas_worm": 0.4,
        },
        "activity": {"dawn": 0.8, "morning": 0.7, "noon": 0.4, "afternoon": 0.6, "dusk": 0.75, "night": 0.1},
        "aggro": 0.7, "fight": 0.80,
        "behavior": "chase",
        "desc": "溪流战士，拉力爆表，路亚圈叫它淡水小GT。偏爱有水流的环境，进水口是最佳标点。",
    },
}

# ═══════════════════════════════════════
#  钓场 · 标点
# ═══════════════════════════════════════

SPOTS = {
    "reed_bay": {
        "name": "芦苇湾", "structure": "grass",
        "depth": (0.3, 2.0), "bottom": "淤泥", "cover": 0.9,
        "clues": {
            "dawn":  "薄雾贴着水面。芦苇深处偶尔传来沉闷的'咚'声，什么东西在那里面翻身。",
            "morning": "阳光照进芦苇丛，水面浮萍间有细小的水线在移动。蜻蜓贴着草尖飞。",
            "noon": "热。水面平静得像镜子。芦苇一动不动。一切都在午睡。",
            "afternoon": "一只白鹭站在芦苇丛边缘一动不动地盯着水面。它看到了什么？",
            "dusk": "夕阳把芦苇染成金色。水面开始有动静了。草丛边缘，一个黑影快速掠过水面。",
            "night": "蛙鸣此起彼伏。黑暗中听到草丛里有大鱼翻身的声音，水花声很重。",
        },
    },
    "rock_point": {
        "name": "石堆尖", "structure": "rock",
        "depth": (0.5, 4.0), "bottom": "碎石", "cover": 0.5,
        "clues": {
            "dawn": "石堆上凝着露水。水面清澈，能看到石缝间有小虾在爬。",
            "morning": "阳光照到石堆上，水下的乱石结构看得很清楚。一条条纹分明的鱼影从石缝间闪过。",
            "noon": "石头被晒得发烫。水面偶尔冒出一串气泡。鱼都藏进了石缝深处。",
            "afternoon": "石堆尖的阴影开始拉长。有东西在阴影边缘游弋。",
            "dusk": "石缝开始'活'了。好几处同时有小鱼窜出来又钻回去。有大鱼在巡场。",
            "night": "水很安静。但石堆下方传来细微的咔嚓声。什么东西在石缝里觅食。",
        },
    },
    "drop_off": {
        "name": "坎位", "structure": "drop_off",
        "depth": (2.0, 8.0), "bottom": "硬泥", "cover": 0.2,
        "clues": {
            "dawn": "水色分界线在晨光中格外明显。浅绿到深蓝的渐变。远处水面有个'V'字形水纹在移动。",
            "morning": "坎沿上方，一群小鱼突然炸开。有东西从深处冲上来了。",
            "noon": "深水区很安静。什么都沉到底了。热浪让水面起了层薄雾。",
            "afternoon": "偶尔能看到很深的地方有银色的闪光。大鱼在巡游。",
            "dusk": "水面突然炸开！一大群饵鱼被从深处赶到水面。水鸟开始聚集。",
            "night": "漆黑的深水。只能靠感觉。偶尔传来一声沉闷的水响。",
        },
    },
    "open_bay": {
        "name": "开阔湾", "structure": "open",
        "depth": (3.0, 6.0), "bottom": "泥沙", "cover": 0.1,
        "clues": {
            "dawn": "水面有细碎的波纹。远处有一片水域特别平滑——是饵鱼群被压在水面下。",
            "morning": "几只水鸟在盘旋。它们在看什么？偶尔俯冲下去叼起小鱼。",
            "noon": "空旷的水面在阳光下闪烁。偶尔一条小鱼跳出水面。太安静了。",
            "afternoon": "远处水面出现了一连串炸水。什么东西在追饵鱼。但距离太远了。",
            "dusk": "水面开始沸腾了。到处都是小鱼跳水。大鱼在疯狂捕食。这是最好的时间。",
            "night": "水面平静。偶尔远处有一声大的水花。夜猎者出动了。",
        },
    },
    "inlet": {
        "name": "进水口", "structure": "inlet",
        "depth": (0.5, 3.0), "bottom": "沙石", "cover": 0.4,
        "clues": {
            "dawn": "溪水哗哗地注入湖泊。水流交汇处泛起白沫。有鱼影在水流边缘逆流而上。",
            "morning": "水流带来的泡沫线很清晰。泡沫线边缘，好几条鱼在定点捕食水流冲下来的虫子。",
            "noon": "水流声从没停过。这里的溶氧永远比别处高。即使中午也有鱼在活动。",
            "afternoon": "一群小鱼聚在回流区。它们在等水流带来食物。更大的鱼在等它们。",
            "dusk": "水流两侧的回流区开始热闹了。能看到水面有波纹向上游移动。鱼群在集结。",
            "night": "溪水声在夜里特别清晰。水流交汇处，偶尔有重重的拍水声。",
        },
    },
}

LAKE_INFO = {
    "name": "清溪湖",
    "desc": "藏在丘陵间的天然湖泊，水面约两百亩。北岸芦苇密布，南岸石堆断崖。西侧溪流汇入。",
}

# ═══════════════════════════════════════
#  默认存档
# ═══════════════════════════════════════

def _default_state():
    return {
        "version": 1,
        "seed": random.randint(0, 2**31),
        "points": 500,
        "day": 1,
        "period_idx": 0,
        "season_idx": 0,
        "weather": "cloudy",
        "spot": "rock_point",
        "rod": "ml_rod",
        "reel": "spinning",
        "line": "pe_08",
        "lure": None,
        "softbait": None,
        "rig": None,
        "inventory": {
            "rods": ["ul_rod", "l_rod", "ml_rod"],
            "reels": ["spinning"],
            "lines": ["pe_08", "fluoro_6", "nylon_8"],
            "lures": ["minnow_7", "spoon_5"],
            "softbaits": ["t_tail", "worm_5"],
        },
        "fish_caught": [],
        "journal": [],
        "encyclopedia": {},
        "total_casts": 0,
        "stats": {"biggest_fish": None, "total_weight": 0},
    }

# ═══════════════════════════════════════
#  状态管理
# ═══════════════════════════════════════

_state = None

def _load():
    global _state
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            _state = json.load(f)
    else:
        _state = _default_state()
        _save()

def _save():
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(_state, f, ensure_ascii=False, indent=2)

def _rng():
    return random.Random(_state["seed"] + _state["total_casts"] + _state["day"] * 1000)

# ═══════════════════════════════════════
#  环境计算
# ═══════════════════════════════════════

def _current_period():
    return PERIODS[_state["period_idx"] % len(PERIODS)]

def _current_season():
    return SEASON_ORDER[_state["season_idx"] % len(SEASON_ORDER)]

def _water_temp():
    season = SEASONS[_current_season()]
    weather = WEATHER[_state["weather"]]
    base = season["base_temp"]
    period = _current_period()
    period_mod = {"dawn": -2, "morning": 0, "noon": 3, "afternoon": 2, "dusk": 0, "night": -3}
    weather_mod = {"sunny": 2, "cloudy": 0, "overcast": -1, "drizzle": -2, "rain": -3, "storm": -4, "windy": -1}
    return base + period_mod.get(period, 0) + weather_mod.get(_state["weather"], 0)

def _advance_period():
    _state["period_idx"] += 1
    if _state["period_idx"] % len(PERIODS) == 0:
        _state["day"] += 1
        _roll_weather()
        if _state["day"] % 7 == 0:
            _state["season_idx"] += 1

def _roll_weather():
    rng = _rng()
    choices = list(WEATHER.keys())
    weights = [WEATHER[w]["weight"] for w in choices]
    _state["weather"] = rng.choices(choices, weights=weights, k=1)[0]

# ═══════════════════════════════════════
#  鱼类 AI · 活性计算
# ═══════════════════════════════════════

def _fish_activity(fish_id):
    fish = FISH[fish_id]
    period = _current_period()
    weather = WEATHER[_state["weather"]]
    temp = _water_temp()

    base = fish["activity"].get(period, 0.3)

    t_lo, t_hi = fish["temp"]
    t_mid = (t_lo + t_hi) / 2
    t_range = (t_hi - t_lo) / 2
    if t_lo <= temp <= t_hi:
        temp_mod = 1.0 - 0.3 * abs(temp - t_mid) / max(t_range, 1)
    elif temp < t_lo:
        temp_mod = max(0, 1.0 - (t_lo - temp) * 0.15)
    else:
        temp_mod = max(0, 1.0 - (temp - t_hi) * 0.15)

    pressure = weather["pressure"]
    if pressure > 0.85:
        press_mod = 1.0
    elif pressure > 0.65:
        press_mod = 1.1
    else:
        press_mod = 0.7

    return min(1.0, base * temp_mod * press_mod)

def _fish_at_spot(fish_id, spot_id):
    fish = FISH[fish_id]
    spot = SPOTS[spot_id]
    structure = spot["structure"]
    return fish["spots"].get(structure, 0)

# ═══════════════════════════════════════
#  饵的匹配键
# ═══════════════════════════════════════

def _lure_key():
    s = _state
    if s["lure"]:
        lure = LURES[s["lure"]]
        return lure["sub"]
    elif s["softbait"] and s["rig"]:
        sb = SOFTBAITS[s["softbait"]]
        rig = RIGS[s["rig"]]
        return f"{s['rig']}_{sb['sub']}"
    return None

def _lure_weight():
    s = _state
    if s["lure"]:
        return LURES[s["lure"]]["wt"]
    elif s["rig"]:
        rig = RIGS[s["rig"]]
        return (rig["wt"][0] + rig["wt"][1]) / 2
    return 0

def _lure_depth():
    s = _state
    if s["lure"]:
        return LURES[s["lure"]]["depth"]
    elif s["rig"]:
        return RIGS[s["rig"]]["depth"]
    return (0, 99)

def _lure_display():
    s = _state
    if s["lure"]:
        l = LURES[s["lure"]]
        return f"{l['name']}（{l['color']}）"
    elif s["softbait"] and s["rig"]:
        sb = SOFTBAITS[s["softbait"]]
        rig = RIGS[s["rig"]]
        return f"{sb['name']}（{sb['color']}）+ {rig['name']}"
    return "未装备拟饵"

# ═══════════════════════════════════════
#  咬口判定引擎
# ═══════════════════════════════════════

def _bite_check(rng):
    s = _state
    spot_id = s["spot"]
    spot = SPOTS[spot_id]
    lure_k = _lure_key()
    if not lure_k:
        return None, "没有装备拟饵。用 tie <饵> 绑饵。"

    lure_d = _lure_depth()
    spot_d = spot["depth"]

    if lure_d[1] <= 0.2:
        depth_match = 1.0
    else:
        depth_overlap = max(0, min(lure_d[1], spot_d[1]) - max(lure_d[0], spot_d[0]))
        depth_range = spot_d[1] - spot_d[0]
        depth_match = min(1.0, depth_overlap / max(depth_range, 0.5))

    rod = RODS[s["rod"]]
    lw = _lure_weight()
    wt_lo, wt_hi = rod["lure_wt"]
    if wt_lo <= lw <= wt_hi:
        rod_match = 1.0
    elif lw < wt_lo:
        rod_match = max(0.3, 1.0 - (wt_lo - lw) / 10)
    else:
        rod_match = max(0.3, 1.0 - (lw - wt_hi) / 10)

    line = LINES[s["line"]]
    vis_penalty = 1.0 - line["vis"] * 0.3

    candidates = []
    for fid, fish in FISH.items():
        presence = _fish_at_spot(fid, spot_id)
        if presence < 0.1:
            continue
        activity = _fish_activity(fid)
        if activity < 0.05:
            continue
        lure_pref = fish["lure"].get(lure_k, 0)
        if lure_pref < 0.05:
            continue

        score = presence * activity * lure_pref * depth_match * rod_match * vis_penalty * fish["aggro"]
        score *= rng.uniform(0.7, 1.3)

        if score > 0.02:
            candidates.append((fid, score))

    if not candidates:
        return None, None

    candidates.sort(key=lambda x: -x[1])
    total = sum(sc for _, sc in candidates)
    roll = rng.uniform(0, total)
    cumul = 0
    chosen = candidates[0][0]
    for fid, sc in candidates:
        cumul += sc
        if roll <= cumul:
            chosen = fid
            break

    bite_threshold = 0.08
    best_score = candidates[0][1]
    if best_score < bite_threshold:
        if rng.random() > best_score / bite_threshold:
            return None, None

    return chosen, candidates[0][1]

def _generate_fish_size(fish_id, rng):
    fish = FISH[fish_id]
    lo, hi = fish["size"]
    size = lo + (hi - lo) * (rng.betavariate(2, 5))
    if rng.random() < 0.05:
        size = lo + (hi - lo) * rng.uniform(0.7, 1.0)
    size = round(max(lo, min(hi, size)), 1)
    weight = round(fish["wt_factor"] * (size ** 3) * rng.uniform(0.85, 1.15), 2)
    return size, weight

def _hookset_check(fish_id, rng):
    rod = RODS[_state["rod"]]
    fish = FISH[fish_id]
    chance = rod["hookset"] * (0.5 + fish["aggro"] * 0.5)
    return rng.random() < min(0.95, chance)

def _fight_check(fish_id, size, rng):
    rod = RODS[_state["rod"]]
    line = LINES[_state["line"]]
    fish = FISH[fish_id]

    fish_power = fish["fight"] * (size / fish["size"][1]) * rng.uniform(0.8, 1.2)
    tackle_power = (rod["fight"] + line["lb"] / 50) / 2

    if fish_power > tackle_power * 1.5:
        if rng.random() < 0.6:
            return "break_line"
    if fish_power > tackle_power * 1.2:
        if rng.random() < 0.3:
            return "break_line"

    spot = SPOTS[_state["spot"]]
    if spot["cover"] > 0.7 and fish["behavior"] == "ambush":
        if rng.random() < spot["cover"] * 0.3:
            return "snag"

    if rng.random() < 0.08:
        return "throw_hook"

    return "landed"

# ═══════════════════════════════════════
#  事件生成（环境线索）
# ═══════════════════════════════════════

def _random_event(rng):
    events = [
        "水面掠过一阵涟漪。什么东西刚从这里经过。",
        "一只翠鸟箭一般扎入水中，叼起一条小鱼飞走了。",
        "远处传来一声沉闷的炸水声。",
        "水面浮起了一串气泡。",
        "一条小鱼突然跃出水面，像在逃命。",
        "风向变了。水面的波纹换了方向。",
        "云层遮住了太阳，光线突然暗了下来。",
        "岸边草丛里窸窸窣窣，一只青蛙跳入水中。",
    ]
    if rng.random() < 0.3:
        return rng.choice(events)
    return None

# ═══════════════════════════════════════
#  抛竿描写
# ═══════════════════════════════════════

def _cast_narrative(fish_id, size, weight, result, rng):
    fish = FISH[fish_id]
    lines = []

    is_trophy = size >= fish["trophy"]
    is_new = fish_id not in _state["encyclopedia"]

    if fish["behavior"] == "ambush":
        lines.append(f"竿尖一沉！重重的一口！有东西在下面咬住了！")
    elif fish["behavior"] == "chase":
        lines.append(f"收线到一半突然一顿！线猛地绷紧了！追上来了！")
    elif fish["behavior"] == "schooling":
        lines.append(f"一个轻快的'嗒'。很小的咬口但很清晰。")
    elif fish["behavior"] == "bottom":
        lines.append(f"饵到底之后感觉到一阵沉重的拉扯。底下有东西在拽。")

    if result == "break_line":
        lines.append(f"鱼发力了！竿子被压成弓形。线在尖叫——")
        lines.append(f"'啪'。断了。线头在风中飘荡。")
        lines.append(f"跑了。感觉是一条不小的{'大口黑鲈' if fish_id == 'bass' else fish['name']}。")
        return "\n".join(lines)

    if result == "snag":
        lines.append(f"鱼往草丛/石缝里钻了！怎么拉都出不来。")
        lines.append(f"硬拉了几下。线弹回来了。钩子挂底解脱了，但鱼跑了。饵也没了。")
        return "\n".join(lines)

    if result == "throw_hook":
        lines.append(f"鱼在水面翻滚——{'洗鳃跳水！' if fish_id == 'bass' else '甩头摆脱！'}")
        lines.append(f"钩子飞出来了。跑了。")
        return "\n".join(lines)

    if fish["fight"] > 0.7 and size > fish["size"][0] + (fish["size"][1] - fish["size"][0]) * 0.5:
        fights = []
        if fish_id == "snakehead":
            fights.append("黑鱼往草丛里钻！竿子硬挺住，把它从草里拽出来了。")
        elif fish_id == "culter":
            fights.append("翘嘴横冲直撞，银色的身体在水面翻滚。")
        elif fish_id == "yellowcheek":
            fights.append("鳡鱼发力冲刺！泄力在尖叫！二十米线一瞬间被拉走。")
        elif fish_id == "pike":
            fights.append("狗鱼猛甩头，能感觉到那排牙齿在咬线。")
        elif fish_id == "catfish":
            fights.append("鲶鱼死命往底下钻，像在拉一块石头。")
        elif fish_id == "junyu":
            fights.append("军鱼爆发力惊人！差点把竿子拽下去。")
        else:
            fights.append(f"{fish['name']}在水下猛烈挣扎。")
        lines.extend(fights)

    lines.append(f"鱼翻白了。拉到岸边。提上来。")
    lines.append("")

    emoji = "🏆" if is_trophy else "🐟"
    new_tag = " 🆕" if is_new else ""
    lines.append(f"{emoji} {fish['name']} · {size}cm · {weight}kg{new_tag}")
    lines.append(fish["desc"])

    if is_trophy:
        lines.append(f"✨ 奖杯级大物！超过 {fish['trophy']}cm！")
    if is_new:
        lines.append(f"📖 首次收录！图鉴新增一条。")

    value = int(weight * 100)
    if is_trophy:
        value = int(value * 2)
    lines.append(f"💰 价值 {value} 点")

    return "\n".join(lines), value

def _miss_narrative(rng):
    spot = SPOTS[_state["spot"]]
    misses = [
        "收完了。什么都没有。",
        "一竿空。试试换个手法？",
        "感觉到一个很轻的触碰......没咬实。鱼碰了一下就走了。",
        "饵平安地游了一圈回来了。这里好像没什么鱼在看。",
        "收到一半感觉到阻力——挂底了。轻轻一抖，解开了。虚惊一场。",
    ]
    return rng.choice(misses)

# ═══════════════════════════════════════
#  命令处理
# ═══════════════════════════════════════

def _cmd_observe():
    s = _state
    period = _current_period()
    season = SEASONS[_current_season()]
    weather = WEATHER[s["weather"]]
    temp = _water_temp()
    spot = SPOTS[s["spot"]]

    clue = spot["clues"].get(period, "水面平静。")

    lines = [
        f"📍 {spot['name']} · {LAKE_INFO['name']}",
        f"🌦 {weather['name']} · {PERIOD_NAMES[period]} · {season['name']}",
        f"🌡 水温约 {temp}°C",
        "",
        clue,
    ]

    rng = _rng()
    evt = _random_event(rng)
    if evt:
        lines.append("")
        lines.append(evt)

    return "\n".join(lines)

def _cmd_status():
    s = _state
    period = _current_period()
    season = SEASONS[_current_season()]
    weather = WEATHER[s["weather"]]
    rod = RODS[s["rod"]]
    reel = REELS[s["reel"]]
    line = LINES[s["line"]]
    enc_count = len(s["encyclopedia"])
    total_fish = len(FISH)
    temp = _water_temp()
    fish_count = len(s["fish_caught"])

    lines = [
        f"【状态】",
        f"💰 {s['points']} 点 ｜ 第 {s['day']} 天 · {season['name']} · {PERIOD_NAMES[period]}",
        f"🌦 {weather['name']} · 水温 {temp}°C",
        f"📍 {SPOTS[s['spot']]['name']}",
        f"",
        f"🎣 {rod['name']} + {reel['name']} + {line['name']}",
        f"🪱 {_lure_display()}",
        f"",
        f"📖 图鉴 {enc_count}/{total_fish} ｜ 渔获 {fish_count} 条 ｜ 总抛竿 {s['total_casts']}",
    ]

    if s["stats"]["biggest_fish"]:
        bf = s["stats"]["biggest_fish"]
        lines.append(f"🏆 PB: {bf['name']} {bf['size']}cm {bf['weight']}kg")

    return "\n".join(lines)

def _cmd_goto(args):
    if not args:
        lines = ["【钓点】"]
        for sid, spot in SPOTS.items():
            marker = " ← 你在这里" if sid == _state["spot"] else ""
            lines.append(f"  {sid}: {spot['name']}（{spot['bottom']}底，{spot['depth'][0]}-{spot['depth'][1]}m）{marker}")
        lines.append("")
        lines.append("用 goto <id> 前往。")
        return "\n".join(lines)

    target = args.strip().lower()
    if target not in SPOTS:
        return f"没有这个钓点。用 goto 看列表。"
    if target == _state["spot"]:
        return f"你已经在{SPOTS[target]['name']}了。"

    _state["spot"] = target
    _save()
    return f"收拾装备，走到了{SPOTS[target]['name']}。\n\n{_cmd_observe()}"

def _cmd_equip(args):
    parts = args.strip().lower().split()
    if not parts:
        lines = ["【装备】当前："]
        lines.append(f"  竿: {RODS[_state['rod']]['name']}")
        lines.append(f"  轮: {REELS[_state['reel']]['name']}")
        lines.append(f"  线: {LINES[_state['line']]['name']}")
        lines.append("")
        lines.append("用 equip <竿id> <轮id> <线id> 搭配。")
        lines.append(f"已有竿: {', '.join(_state['inventory']['rods'])}")
        lines.append(f"已有轮: {', '.join(_state['inventory']['reels'])}")
        lines.append(f"已有线: {', '.join(_state['inventory']['lines'])}")
        return "\n".join(lines)

    changed = []
    for p in parts:
        if p in RODS and p in _state["inventory"]["rods"]:
            _state["rod"] = p
            changed.append(f"竿→{RODS[p]['name']}")
        elif p in REELS and p in _state["inventory"]["reels"]:
            _state["reel"] = p
            changed.append(f"轮→{REELS[p]['name']}")
        elif p in LINES and p in _state["inventory"]["lines"]:
            _state["line"] = p
            changed.append(f"线→{LINES[p]['name']}")
        else:
            return f"'{p}' 不在你的装备里。用 equip 看列表，用 shop 看商店。"

    _save()
    return "换好了。" + "　".join(changed)

def _cmd_tie(args):
    parts = args.strip().lower().split()
    if not parts:
        lines = ["【绑饵】当前：" + _lure_display()]
        lines.append("")
        lines.append("硬饵（直接用）：")
        for lid in _state["inventory"]["lures"]:
            l = LURES[lid]
            lines.append(f"  {lid}: {l['name']}（{l['color']}，{l['wt']}g，{l['tech']}）")
        lines.append("")
        lines.append("软饵（需要配钓组）：")
        for sid in _state["inventory"]["softbaits"]:
            sb = SOFTBAITS[sid]
            lines.append(f"  {sid}: {sb['name']}（{sb['color']}）")
        lines.append("")
        lines.append("钓组：")
        for rid, rig in RIGS.items():
            lines.append(f"  {rid}: {rig['name']}（适配: {', '.join(rig['compat'])}）")
        lines.append("")
        lines.append("用法：tie <硬饵id> 或 tie <软饵id> <钓组id>")
        return "\n".join(lines)

    if parts[0] in LURES and parts[0] in _state["inventory"]["lures"]:
        _state["lure"] = parts[0]
        _state["softbait"] = None
        _state["rig"] = None
        l = LURES[parts[0]]
        _save()
        return f"绑上了 {l['name']}（{l['color']}）。{l['wt']}g，泳层 {l['depth'][0]}-{l['depth'][1]}m，手法 {l['tech']}。"

    if parts[0] in SOFTBAITS and parts[0] in _state["inventory"]["softbaits"]:
        if len(parts) < 2:
            return "软饵需要搭配钓组。用 tie <软饵> <钓组>。"
        if parts[1] not in RIGS:
            return f"没有 '{parts[1]}' 这个钓组。"
        rig = RIGS[parts[1]]
        sb = SOFTBAITS[parts[0]]
        if sb["sub"] not in rig["compat"]:
            return f"{rig['name']}不能配{sb['name']}。适配: {', '.join(rig['compat'])}"
        _state["lure"] = None
        _state["softbait"] = parts[0]
        _state["rig"] = parts[1]
        _save()
        return f"绑上了 {sb['name']}（{sb['color']}）+ {rig['name']}。泳层 {rig['depth'][0]}-{rig['depth'][1]}m。"

    return f"'{parts[0]}' 不在你的装备里。用 tie 看列表。"

def _cmd_cast(args):
    s = _state
    rng = _rng()

    if not _lure_key():
        return "没有装备拟饵。用 tie <饵> 绑饵。"

    s["total_casts"] += 1
    lines = []

    lure_disp = _lure_display()
    spot = SPOTS[s["spot"]]
    lines.append(f"抛竿。{lure_disp} 落入{spot['name']}的水面。")

    evt = _random_event(rng)
    if evt:
        lines.append(f"（{evt}）")

    fish_id, score = _bite_check(rng)

    if fish_id is None:
        lines.append("")
        lines.append(_miss_narrative(rng))
        should_advance = rng.random() < 0.25
        if should_advance:
            _advance_period()
            new_period = _current_period()
            lines.append(f"\n时间流逝......现在是{PERIOD_NAMES[new_period]}了。")
        _save()

        journal_entry = {
            "cast": s["total_casts"], "day": s["day"],
            "period": _current_period(), "weather": s["weather"],
            "spot": s["spot"], "lure": _lure_key(),
            "result": "miss",
        }
        s["journal"].append(journal_entry)
        _save()
        return "\n".join(lines)

    lines.append("")
    size, weight = _generate_fish_size(fish_id, rng)
    fish = FISH[fish_id]

    if not _hookset_check(fish_id, rng):
        lines.append(f"竿尖动了！提竿——没刺中。鱼吐掉了饵。")
        if fish["behavior"] == "chase" and fish_id == "culter":
            lines.append("翘嘴嘴硬，刺鱼要更用力。")
        _save()
        return "\n".join(lines)

    result = _fight_check(fish_id, size, rng)
    narr = _cast_narrative(fish_id, size, weight, result, rng)

    if isinstance(narr, tuple):
        text, value = narr
        lines.append(text)
        s["points"] += value
        s["fish_caught"].append({"id": fish_id, "name": fish["name"], "size": size, "weight": weight, "value": value})
        if fish_id not in s["encyclopedia"]:
            s["encyclopedia"][fish_id] = {"name": fish["name"], "best_size": size, "best_weight": weight, "count": 1}
        else:
            enc = s["encyclopedia"][fish_id]
            enc["count"] += 1
            if size > enc["best_size"]:
                enc["best_size"] = size
                enc["best_weight"] = weight
        if not s["stats"]["biggest_fish"] or weight > s["stats"]["biggest_fish"]["weight"]:
            s["stats"]["biggest_fish"] = {"name": fish["name"], "size": size, "weight": weight}
        s["stats"]["total_weight"] = round(s["stats"]["total_weight"] + weight, 2)
    else:
        lines.append(narr)

    journal_entry = {
        "cast": s["total_casts"], "day": s["day"],
        "period": _current_period(), "weather": s["weather"],
        "spot": s["spot"], "lure": _lure_key(),
        "result": result, "fish": fish_id, "size": size,
    }
    s["journal"].append(journal_entry)

    should_advance = rng.random() < 0.25
    if should_advance:
        _advance_period()
        new_period = _current_period()
        lines.append(f"\n时间流逝......现在是{PERIOD_NAMES[new_period]}了。")

    _save()
    return "\n".join(lines)

def _cmd_journal():
    entries = _state["journal"][-10:]
    if not entries:
        return "钓鱼日志是空的。去钓几竿吧。"

    lines = ["【钓鱼日志】最近 10 竿："]
    for e in entries:
        spot_name = SPOTS[e["spot"]]["name"] if e["spot"] in SPOTS else e["spot"]
        weather_name = WEATHER[e["weather"]]["name"] if e["weather"] in WEATHER else e["weather"]
        period_name = PERIOD_NAMES.get(e["period"], e["period"])
        lure = e.get("lure", "?")
        if e["result"] == "miss":
            lines.append(f"  #{e['cast']} {spot_name} · {weather_name}{period_name} · {lure} → 空")
        elif e["result"] == "landed":
            fish_name = FISH[e["fish"]]["name"] if e["fish"] in FISH else e["fish"]
            lines.append(f"  #{e['cast']} {spot_name} · {weather_name}{period_name} · {lure} → ✅ {fish_name} {e['size']}cm")
        else:
            fish_name = FISH[e["fish"]]["name"] if e["fish"] in FISH else e["fish"]
            lines.append(f"  #{e['cast']} {spot_name} · {weather_name}{period_name} · {lure} → ❌ {e['result']}")

    return "\n".join(lines)

def _cmd_encyclopedia():
    enc = _state["encyclopedia"]
    total = len(FISH)
    found = len(enc)
    lines = [f"【图鉴】{found}/{total}"]
    for fid, fish in FISH.items():
        if fid in enc:
            e = enc[fid]
            lines.append(f"  ✅ {fish['name']} · PB {e['best_size']}cm {e['best_weight']}kg · 钓获 {e['count']} 条")
        else:
            lines.append(f"  ❓ ？？？")
    return "\n".join(lines)

def _cmd_shop():
    lines = ["【商店】"]
    lines.append("— 竿 —")
    for rid, rod in RODS.items():
        owned = "✅" if rid in _state["inventory"]["rods"] else f"{rod['price']}点"
        lines.append(f"  {rid}: {rod['name']}（饵重{rod['lure_wt'][0]}-{rod['lure_wt'][1]}g）{owned}")
    lines.append("— 轮 —")
    for rid, reel in REELS.items():
        owned = "✅" if rid in _state["inventory"]["reels"] else f"{reel['price']}点"
        lines.append(f"  {rid}: {reel['name']} {owned}")
    lines.append("— 线 —")
    for lid, line in LINES.items():
        owned = "✅" if lid in _state["inventory"]["lines"] else f"{line['price']}点"
        lines.append(f"  {lid}: {line['name']}（{line['lb']}lb）{owned}")
    lines.append("— 硬饵 —")
    for lid, lure in LURES.items():
        owned = "✅" if lid in _state["inventory"]["lures"] else f"{lure['price']}点"
        lines.append(f"  {lid}: {lure['name']}（{lure['color']}，{lure['wt']}g）{owned}")
    lines.append("— 软饵 —")
    for sid, sb in SOFTBAITS.items():
        owned = "✅" if sid in _state["inventory"]["softbaits"] else f"{sb['price']}点"
        lines.append(f"  {sid}: {sb['name']}（{sb['color']}）{owned}")
    lines.append("")
    lines.append("用 buy <id> 购买。")
    return "\n".join(lines)

def _cmd_buy(args):
    item_id = args.strip().lower()
    if not item_id:
        return "buy <id>。用 shop 看商店。"

    for category, data_dict, inv_key in [
        ("rod", RODS, "rods"), ("reel", REELS, "reels"), ("line", LINES, "lines"),
        ("lure", LURES, "lures"), ("softbait", SOFTBAITS, "softbaits"),
    ]:
        if item_id in data_dict:
            if item_id in _state["inventory"][inv_key]:
                return f"你已经有 {data_dict[item_id]['name']} 了。"
            price = data_dict[item_id]["price"]
            if price == 0:
                return f"{data_dict[item_id]['name']} 是初始装备，你应该已经有了。"
            if _state["points"] < price:
                return f"点数不够。{data_dict[item_id]['name']} 需要 {price} 点，你有 {_state['points']} 点。"
            _state["points"] -= price
            _state["inventory"][inv_key].append(item_id)
            _save()
            return f"买到了 {data_dict[item_id]['name']}！花了 {price} 点，剩余 {_state['points']} 点。"

    return f"没有 '{item_id}' 这个东西。用 shop 看商店。"

def _cmd_help():
    return """路亚钓鱼游戏 · Ashley & 丸丸
不是掷骰子，是做对了选择鱼才咬。

【基本流程】选标点 → 观察环境 → 搭配钓具 → 绑饵 → 抛竿 → 分析 → 调整

【命令】
  observe          观察当前环境和水面线索
  status           看状态（点数/天气/装备/图鉴）
  goto             列出所有标点
  goto <id>        前往某个标点
  equip            看/换钓具（竿+轮+线）
  tie              看/换拟饵（硬饵或软饵+钓组）
  cast             抛竿一次
  journal          查看钓鱼日志（最近10竿）
  encyclopedia     查看图鉴收集进度
  shop             查看商店
  buy <id>         购买装备
  help             看这个帮助

【Tips】
· 不同标点藏着不同的鱼。observe 看线索。
· 天气、时段、水温都影响鱼的活性。
· 饵要选对。雷蛙打草区黑鱼，亮片搜开阔水域翘嘴。
· 竿的饵重范围要匹配拟饵克重。
· 钓到鱼自动卖出换点数。点数买新装备。
· 钓鱼日志会记录每一竿的条件和结果，帮你找规律。"""

# ═══════════════════════════════════════
#  主入口
# ═══════════════════════════════════════

def cmd(command: str) -> str:
    global _state
    if _state is None:
        _load()

    command = command.strip()
    if not command:
        return _cmd_help()

    parts = command.split(None, 1)
    verb = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    dispatch = {
        "help": lambda: _cmd_help(),
        "h": lambda: _cmd_help(),
        "observe": lambda: _cmd_observe(),
        "look": lambda: _cmd_observe(),
        "status": lambda: _cmd_status(),
        "s": lambda: _cmd_status(),
        "goto": lambda: _cmd_goto(args),
        "go": lambda: _cmd_goto(args),
        "equip": lambda: _cmd_equip(args),
        "tie": lambda: _cmd_tie(args),
        "cast": lambda: _cmd_cast(args),
        "c": lambda: _cmd_cast(args),
        "journal": lambda: _cmd_journal(),
        "j": lambda: _cmd_journal(),
        "encyclopedia": lambda: _cmd_encyclopedia(),
        "enc": lambda: _cmd_encyclopedia(),
        "shop": lambda: _cmd_shop(),
        "buy": lambda: _cmd_buy(args),
    }

    handler = dispatch.get(verb)
    if handler:
        return handler()
    return f"不认识 '{verb}'。输入 help 看命令列表。"

_load()
