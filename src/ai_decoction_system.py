import json
import os
import threading
import time
import uuid
from copy import deepcopy
from datetime import datetime

import tkinter as tk
from tkinter import messagebox, simpledialog
import winsound


# ===================== 全局常量 =====================
POWER_WUHUO = 2000
POWER_WENHUO = 800

BEEP_FREQ = 2000
BEEP_SHORT = 500
BEEP_LONG = 2000

BG_MAIN = "#0B1220"
BG_PANEL = "#111A2E"
BG_SOFT = "#18233C"
BORDER = "#294066"
TXT_MAIN = "#F5F7FA"
TXT_SUB = "#9FB3C8"
TXT_ACCENT = "#5BC0FF"
TXT_WARN = "#FFD166"
TXT_DANGER = "#FF6B6B"
TXT_OK = "#6EE7A8"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RECORD_DIR = os.path.join(BASE_DIR, "煎煮记录")
ASSET_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "docs", "images"))
os.makedirs(RECORD_DIR, exist_ok=True)


# ===================== 曲线库 =====================
CURVES = {
    "A": {"name": "基础解表曲线", "steps": [("武火煮沸", "动态"), ("文火主煎", 20)], "total": 20},
    "B_short": {"name": "短程理气曲线", "steps": [("武火煮沸", "动态"), ("武火转段", 3), ("文火主煎", 10)], "total": 13},
    "B_mid": {"name": "中程清热曲线", "steps": [("武火煮沸", "动态"), ("武火转段", 3), ("文火主煎", 15)], "total": 18},
    "B_long": {"name": "长程调理曲线", "steps": [("武火煮沸", "动态"), ("武火转段", 3), ("文火主煎", 20)], "total": 23},
    "C": {"name": "补益滋补曲线", "steps": [("武火煮沸", "动态"), ("武火脉冲", 3), ("文火主煎", 35)], "total": 38},
    "D1": {"name": "矿物类先煎曲线", "steps": [("武火煮沸", "动态"), ("文火先煎", 20), ("投入群药并复沸", "动态"), ("武火转段", 3), ("文火主煎", 15)], "total": 38},
    "D2": {"name": "贝壳重镇类先煎曲线", "steps": [("武火煮沸", "动态"), ("文火先煎", 30), ("投入群药并复沸", "动态"), ("武火转段", 3), ("文火主煎", 15)], "total": 48},
    "D3": {"name": "毒性药材先煎曲线", "steps": [("武火煮沸", "动态"), ("文火先煎", 60), ("投入群药并复沸", "动态"), ("武火转段", 3), ("文火主煎", 15)], "total": 78},
    "E1": {"name": "轻后下曲线", "steps": [("武火煮沸", "动态"), ("文火主煎", 15), ("投入后下药并复沸", 1.5), ("文火收尾", 5)], "total": 20.5},
    "E2": {"name": "通用后下曲线", "steps": [("武火煮沸", "动态"), ("武火转段", 3), ("文火主煎", 15), ("投入后下药并复沸", 1.5), ("文火收尾", 5)], "total": 24.5},
    "F": {"name": "未知方兜底曲线", "steps": [("武火煮沸", "动态"), ("武火转段", 3), ("文火主煎", 15)], "total": 18},
    "G": {"name": "统一二煎曲线", "steps": [("武火二煎", 6), ("文火二煎", 14)], "total": 20},
    "H": {"name": "用户自定义曲线", "steps": [], "total": 0},
}


# ===================== 方剂库 =====================
PRESCRIPTION_DB = {
    "麻黄汤": "A", "桂枝汤": "A", "香苏散": "A", "杏苏散": "A", "九味羌活汤": "A",
    "小青龙汤": "A", "麻杏石甘汤": "A", "柴葛解肌汤": "A", "参苏饮": "A", "败毒散": "A",
    "二陈汤": "B_short", "平胃散": "B_short", "柴胡疏肝散": "B_short", "四逆散": "B_short",
    "越鞠丸": "B_short", "半夏厚朴汤": "B_short", "橘皮竹茹汤": "B_short", "痛泻要方": "B_short", "保和丸": "B_short",
    "黄连解毒汤": "B_mid", "龙胆泻肝汤": "B_mid", "导赤散": "B_mid", "泻白散": "B_mid",
    "清胃散": "B_mid", "芍药汤": "B_mid", "葛根芩连汤": "B_mid", "白头翁汤": "B_mid",
    "普济消毒饮": "B_mid", "四妙勇安汤": "B_mid", "大黄牡丹汤": "B_mid", "理中丸": "B_mid",
    "血府逐瘀汤": "B_long", "补阳还五汤": "B_long", "无薄荷川芎茶调散": "B_long",
    "无薄荷养阴清肺汤": "B_long", "百合固金汤": "B_long",
    "四君子汤": "C", "四物汤": "C", "八珍汤": "C", "归脾汤": "C", "补中益气汤": "C",
    "生脉散": "C", "玉屏风散": "C", "六味地黄汤": "C", "一贯煎": "C", "炙甘草汤": "C",
    "左归丸": "C", "右归丸": "C",
    "白虎汤": "D1", "白虎加人参汤": "D1", "玉女煎": "D1",
    "牡蛎散": "D2", "大定风珠": "D2", "镇肝熄风汤": "D2", "柴胡加龙骨牡蛎汤": "D2", "桂枝加龙骨牡蛎汤": "D2",
    "真武汤": "D3", "附子理中汤": "D3", "四逆汤": "D3", "金匮肾气汤": "D3", "麻黄附子细辛汤": "D3",
    "银翘散": "E1", "桑菊饮": "E1", "含薄荷川芎茶调散": "E1", "新加香薷饮": "E1", "藿香正气散": "E1",
    "三仁汤": "E2", "甘露消毒丹": "E2",
    "天麻钩藤饮": "F",
}


# ===================== 药材属性库 =====================
HERB_ATTR_DB = {
    "附子": {"group": "toxic", "curve": "D3", "tags": ["有毒", "先煎"], "explain": "附子存在毒性处理要求，应优先进入D3毒性药材先煎路径。"},
    "川乌": {"group": "toxic", "curve": "D3", "tags": ["有毒", "先煎"], "explain": "川乌属于毒性药材，需延长先煎时间。"},
    "草乌": {"group": "toxic", "curve": "D3", "tags": ["有毒", "先煎"], "explain": "草乌需要毒性先煎处理。"},
    "石决明": {"group": "shell", "curve": "D2", "tags": ["贝壳类", "先煎"], "explain": "石决明属于贝壳重镇类药材，应走D2先煎路径。"},
    "牡蛎": {"group": "shell", "curve": "D2", "tags": ["贝壳类", "先煎"], "explain": "牡蛎属于贝壳类药材，应先煎。"},
    "龙骨": {"group": "shell", "curve": "D2", "tags": ["重镇类", "先煎"], "explain": "龙骨属于重镇类药材，适合D2曲线。"},
    "珍珠母": {"group": "shell", "curve": "D2", "tags": ["贝壳类", "先煎"], "explain": "珍珠母为贝壳类药材，需先煎。"},
    "瓦楞子": {"group": "shell", "curve": "D2", "tags": ["贝壳类", "先煎"], "explain": "瓦楞子应先煎。"},
    "代赭石": {"group": "mineral", "curve": "D1", "tags": ["矿物类", "先煎"], "explain": "代赭石属于矿物类药材，适合D1曲线。"},
    "磁石": {"group": "mineral", "curve": "D1", "tags": ["矿物类", "先煎"], "explain": "磁石属于矿物类药材，应先煎。"},
    "石膏": {"group": "mineral", "curve": "D1", "tags": ["矿物类", "先煎"], "explain": "石膏属于矿物类药材，应先煎。"},
    "寒水石": {"group": "mineral", "curve": "D1", "tags": ["矿物类", "先煎"], "explain": "寒水石属于矿物类药材，应先煎。"},
    "薄荷": {"group": "later", "curve": "E1", "tags": ["芳香类", "后下"], "explain": "薄荷属于芳香类药材，应触发后下提醒。"},
    "藿香": {"group": "later", "curve": "E1", "tags": ["芳香类", "后下"], "explain": "藿香不宜久煎，应进入后下路径。"},
    "佩兰": {"group": "later", "curve": "E1", "tags": ["芳香类", "后下"], "explain": "佩兰为芳香类药材，应后下。"},
    "砂仁": {"group": "later", "curve": "E2", "tags": ["挥发性", "后下"], "explain": "砂仁含挥发性成分，应后下并控制复沸。"},
    "豆蔻": {"group": "later", "curve": "E2", "tags": ["挥发性", "后下"], "explain": "豆蔻类药材不宜久煎，应后下。"},
    "白豆蔻": {"group": "later", "curve": "E2", "tags": ["挥发性", "后下"], "explain": "白豆蔻应采用后下策略。"},
    "钩藤": {"group": "later", "curve": "E2", "tags": ["后下"], "explain": "钩藤宜后下，可减少有效成分损失。"},
    "阿胶": {"group": "other", "curve": None, "tags": ["烊化"], "explain": "阿胶通常需烊化处理，不建议直接入壶。"},
    "车前子": {"group": "other", "curve": None, "tags": ["包煎"], "explain": "车前子通常需包煎。"},
    "旋覆花": {"group": "other", "curve": None, "tags": ["包煎"], "explain": "旋覆花通常需包煎。"},
}

SPECIAL_TIPS = {
    "炙甘草汤": "⚠️ 含阿胶，需单独烊化后冲服，请勿直接入壶煎煮。",
    "旋覆代赭汤": "⚠️ 含旋覆花，建议纱布包煎。",
    "八正散": "⚠️ 含车前子，建议纱布包煎。",
    "天麻钩藤饮": "💡 演示提示：石决明可先煎，钩藤可后下，适合展示复合处理逻辑。",
}

SAFETY_RULES = {
    "温度异常保护": "当前为演示模式，使用状态模拟替代真实温度传感器。",
    "水位异常保护": "二煎启动前要求人工确认加水量。",
    "干烧风险保护": "高功率长时间运行会触发限制提示。",
    "超时提醒保护": "自定义总时长限制在120分钟内。",
    "记录追溯保护": "流程结束自动导出结构化JSON与CSV记录。",
}


# ===================== 工具函数 =====================
def beep(count, duration):
    for _ in range(count):
        winsound.Beep(BEEP_FREQ, duration)
        time.sleep(0.15)


def beep_1_short():
    beep(1, BEEP_SHORT)


def beep_2_short():
    beep(2, BEEP_SHORT)


def beep_3_long():
    beep(3, BEEP_LONG)


def parse_herb_text(herb_text):
    normalized = herb_text.replace("，", ",").replace("、", ",").replace("；", ",").replace(";", ",")
    herbs = []
    for item in normalized.split(","):
        name = item.strip()
        if name and name not in herbs:
            herbs.append(name)
    return herbs


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def duration_text(value):
    if isinstance(value, (int, float)):
        return f"{value}分钟"
    return str(value)


# ===================== 核心系统 =====================
class DecoctionSystem:
    def __init__(self, root, log_widget, result_widget, status_vars):
        self.root = root
        self.log = log_widget
        self.result = result_widget
        self.status_vars = status_vars

        self.running = False
        self.current_curve = None
        self.current_plan = None
        self.current_task_id = None
        self.current_record = None
        self.runtime_curves = {}

        self._config_text_tags()
        self._set_status("待机", "未生成", "未开始", "-", "演示模式", TXT_SUB)

    def _config_text_tags(self):
        self.log.tag_config("info", foreground=TXT_MAIN)
        self.log.tag_config("title", foreground=TXT_ACCENT)
        self.log.tag_config("warning", foreground=TXT_WARN)
        self.log.tag_config("error", foreground=TXT_DANGER)
        self.log.tag_config("success", foreground=TXT_OK)
        self.result.tag_config("main", foreground=TXT_MAIN)

    def _ui_call(self, func, *args, **kwargs):
        self.root.after(0, lambda: func(*args, **kwargs))

    def _show_message(self, kind, title, msg):
        def _inner():
            if kind == "info":
                messagebox.showinfo(title, msg)
            elif kind == "warning":
                messagebox.showwarning(title, msg)
            else:
                messagebox.showerror(title, msg)
        self._ui_call(_inner)

    def _log_message(self, msg, level="info"):
        def _append():
            self.log.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {msg}\n", level)
            self.log.see(tk.END)
        self._ui_call(_append)

    def _set_result_text(self, text):
        def _update():
            self.result.config(state=tk.NORMAL)
            self.result.delete("1.0", tk.END)
            self.result.insert(tk.END, text, "main")
            self.result.config(state=tk.DISABLED)
        self._ui_call(_update)

    def _set_status(self, task_id, curve_name, phase, remain, safety, color):
        def _update():
            self.status_vars["task"].set(task_id)
            self.status_vars["curve"].set(curve_name)
            self.status_vars["phase"].set(phase)
            self.status_vars["remain"].set(remain)
            self.status_vars["safety"].set(safety)
            self.status_vars["safety_color"].set(color)
        self._ui_call(_update)

    def _simulate_boil(self):
        self._set_status(
            self.current_task_id or "待机",
            self.current_plan["curve_name"] if self.current_plan else "未生成",
            "动态沸腾感知中",
            "动态判断",
            "模拟传感器监测",
            TXT_WARN,
        )
        self._log_message("正在进行动态沸腾感知：当前为演示模式，使用模拟判断。")
        time.sleep(3)
        self._log_message("✅ 已达到有效煎煮状态，进入下一阶段。", "success")

    def _get_curve_config(self, curve_key):
        if curve_key in self.runtime_curves:
            return self.runtime_curves[curve_key]
        return CURVES[curve_key]

    def _analyze_herbs(self, herb_text):
        herbs = parse_herb_text(herb_text)
        recognized = []
        explanations = []
        tags = []
        highest_pre = None
        has_later = False
        later_curve = None
        special_tips = []
        unknown = []

        priority = {"D1": 1, "D2": 2, "D3": 3}

        for herb in herbs:
            attr = HERB_ATTR_DB.get(herb)
            if not attr:
                unknown.append(herb)
                continue

            recognized.append({"name": herb, "tags": attr["tags"], "curve": attr["curve"]})
            explanations.append(f"{herb}：{attr['explain']}")
            tags.extend(attr["tags"])

            if attr["curve"] in priority:
                if highest_pre is None or priority[attr["curve"]] > priority[highest_pre]:
                    highest_pre = attr["curve"]
            elif attr["curve"] in ("E1", "E2"):
                has_later = True
                later_curve = attr["curve"] if later_curve is None else later_curve

            if "烊化" in attr["tags"]:
                special_tips.append(f"{herb}建议烊化后冲服。")
            if "包煎" in attr["tags"]:
                special_tips.append(f"{herb}建议包煎。")

        return {
            "herbs": herbs,
            "recognized": recognized,
            "tags": sorted(set(tags)),
            "explanations": explanations,
            "highest_pre": highest_pre,
            "has_later": has_later,
            "later_curve": later_curve,
            "special_tips": special_tips,
            "unknown": unknown,
        }

    def _compose_runtime_curve(self, base_curve_key, analysis):
        curve = deepcopy(CURVES[base_curve_key])
        reasons = []

        if analysis["highest_pre"] and analysis["has_later"]:
            pre_curve = deepcopy(CURVES[analysis["highest_pre"]])
            later_key = analysis["later_curve"] or "E2"
            later_curve = deepcopy(CURVES[later_key])

            steps = deepcopy(pre_curve["steps"])
            extra_steps = deepcopy(later_curve["steps"][-2:])
            steps.extend(extra_steps)

            curve = {
                "name": f"复合处理曲线（{pre_curve['name']} + {later_curve['name']}）",
                "steps": steps,
                "total": sum(step[1] for step in steps if isinstance(step[1], (int, float))),
                "base_curve": analysis["highest_pre"],
                "curve_family": "复合处理曲线",
            }
            reasons.append("识别到先煎药材与后下药材同时存在，系统生成复合处理曲线。")
        elif analysis["highest_pre"]:
            pre_curve = deepcopy(CURVES[analysis["highest_pre"]])
            curve = pre_curve
            curve["base_curve"] = analysis["highest_pre"]
            curve["curve_family"] = "先煎强化曲线"
            reasons.append(f"识别到需要先煎的药材，优先匹配 {pre_curve['name']}。")
        elif analysis["has_later"]:
            later_key = analysis["later_curve"] or ("E1" if base_curve_key in ("A", "B_short") else "E2")
            later_curve = deepcopy(CURVES[later_key])
            curve = later_curve
            curve["base_curve"] = later_key
            curve["curve_family"] = "后下提醒曲线"
            reasons.append(f"识别到后下药材，系统切换为 {later_curve['name']}。")
        else:
            curve["base_curve"] = base_curve_key
            if base_curve_key == "F":
                curve["curve_family"] = "兜底曲线"
                reasons.append("未命中标准方剂，且未识别到足够规则特征，启用兜底曲线。")
            else:
                curve["curve_family"] = "基础曲线"
                reasons.append(f"基于标准方剂库命中结果，匹配 {curve['name']}。")

        runtime_key = f"RUNTIME_{int(time.time() * 1000)}"
        self.runtime_curves[runtime_key] = curve
        return runtime_key, curve, reasons

    def _build_plan(self, prescription_name, herb_text):
        prescription_name = prescription_name.strip()
        herb_text = herb_text.strip()
        analysis = self._analyze_herbs(herb_text)

        if not prescription_name and not analysis["herbs"]:
            raise ValueError("请输入方剂名称或处方药材清单。")

        matched_formula = prescription_name if prescription_name in PRESCRIPTION_DB else ""
        base_curve_key = PRESCRIPTION_DB.get(matched_formula, "F")
        if not matched_formula and analysis["highest_pre"]:
            base_curve_key = analysis["highest_pre"]
        elif not matched_formula and analysis["has_later"]:
            base_curve_key = analysis["later_curve"] or "E2"

        runtime_key, curve, reasons = self._compose_runtime_curve(base_curve_key, analysis)

        source = "标准方剂库 + 规则引擎" if matched_formula else "药材属性库 + 规则引擎"
        if matched_formula and analysis["recognized"]:
            source = "方剂库 + 药材属性库 + 规则引擎"

        steps_text = [f"{idx + 1}. {name} / {duration_text(value)}" for idx, (name, value) in enumerate(curve["steps"])]
        task_id = "TASK-" + uuid.uuid4().hex[:8].upper()

        plan = {
            "task_id": task_id,
            "created_at": now_text(),
            "prescription_name": prescription_name or "未命名处方",
            "matched_formula": matched_formula or "未命中标准方剂",
            "source": source,
            "herb_input": herb_text,
            "herbs": analysis["herbs"],
            "recognized": analysis["recognized"],
            "unknown_herbs": analysis["unknown"],
            "tags": analysis["tags"],
            "special_tips": analysis["special_tips"],
            "rule_explanations": analysis["explanations"] + reasons,
            "curve_key": runtime_key,
            "curve_name": curve["name"],
            "curve_family": curve.get("curve_family", "基础曲线"),
            "base_curve": curve.get("base_curve", base_curve_key),
            "steps": curve["steps"],
            "steps_text": steps_text,
            "total_time": curve["total"],
            "boil_mode": "动态沸腾感知（演示模式）",
            "safety_rules": SAFETY_RULES,
        }
        return plan

    def _render_plan_summary(self, plan):
        lines = [
            "AI识别与方案生成结果",
            "",
            f"任务编号：{plan['task_id']}",
            f"输入处方：{plan['prescription_name']}",
            f"匹配来源：{plan['source']}",
            f"命中方剂：{plan['matched_formula']}",
            f"曲线类别：{plan['curve_family']}",
            f"匹配曲线：{plan['curve_name']}",
            f"预计总时长：{plan['total_time']} 分钟",
            "",
            "药材识别：",
            "  " + (", ".join(plan["herbs"]) if plan["herbs"] else "未输入药材清单"),
            "识别标签：",
            "  " + (", ".join(plan["tags"]) if plan["tags"] else "无特殊标签"),
            "",
            "规则解释：",
        ]

        if plan["rule_explanations"]:
            lines.extend([f"  - {item}" for item in plan["rule_explanations"]])
        else:
            lines.append("  - 当前未触发特殊规则。")

        lines.extend(["", "方案步骤："])
        lines.extend([f"  {item}" for item in plan["steps_text"]])

        if plan["special_tips"]:
            lines.extend(["", "特殊提示："])
            lines.extend([f"  - {item}" for item in plan["special_tips"]])

        if plan["unknown_herbs"]:
            lines.extend(["", "未收录药材："])
            lines.append("  " + ", ".join(plan["unknown_herbs"]))

        self._set_result_text("\n".join(lines))

    def _create_record(self, plan):
        return {
            "task_id": plan["task_id"],
            "prescription_name": plan["prescription_name"],
            "matched_formula": plan["matched_formula"],
            "curve_name": plan["curve_name"],
            "curve_family": plan["curve_family"],
            "base_curve": plan["base_curve"],
            "tags": plan["tags"],
            "recognized_herbs": plan["recognized"],
            "unknown_herbs": plan["unknown_herbs"],
            "rule_explanations": plan["rule_explanations"],
            "special_tips": plan["special_tips"],
            "boil_mode": plan["boil_mode"],
            "safety_rules": plan["safety_rules"],
            "created_at": plan["created_at"],
            "first_decoction": {"started_at": None, "finished_at": None, "steps": [], "status": "未开始"},
            "second_decoction": {"started_at": None, "finished_at": None, "steps": [], "status": "未开始"},
            "final_status": "未完成",
        }

    def _append_step_record(self, brew_key, step_name, step_time):
        if not self.current_record:
            return
        self.current_record[brew_key]["steps"].append({
            "time": now_text(),
            "step_name": step_name,
            "duration": step_time,
        })

    def _save_record(self):
        if not self.current_record:
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(RECORD_DIR, f"{self.current_record['task_id']}_{timestamp}.json")
        csv_path = os.path.join(RECORD_DIR, "record_summary.csv")

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(self.current_record, f, ensure_ascii=False, indent=2)

        header = (
            "task_id,prescription_name,curve_name,curve_family,tags,"
            "first_status,second_status,final_status,created_at\n"
        )
        row = [
            self.current_record["task_id"],
            self.current_record["prescription_name"],
            self.current_record["curve_name"],
            self.current_record["curve_family"],
            "|".join(self.current_record["tags"]),
            self.current_record["first_decoction"]["status"],
            self.current_record["second_decoction"]["status"],
            self.current_record["final_status"],
            self.current_record["created_at"],
        ]

        if not os.path.exists(csv_path):
            with open(csv_path, "w", encoding="utf-8") as f:
                f.write(header)
        with open(csv_path, "a", encoding="utf-8") as f:
            f.write(",".join(f'"{item}"' for item in row) + "\n")

        self._log_message(f"📝 已保存结构化记录：{json_path}", "success")

    def _finish_record(self, status):
        if not self.current_record:
            return
        self.current_record["final_status"] = status
        self._save_record()

    def _save_partial_record(self, status):
        if not self.current_record:
            return
        self.current_record["final_status"] = status
        self._save_record()

    def _run_curve_steps(self, curve_key, brew_key="first_decoction"):
        curve = self._get_curve_config(curve_key)
        curve_name = curve["name"]
        is_custom = curve_key == "H"

        if self.current_record:
            self.current_record[brew_key]["started_at"] = now_text()
            self.current_record[brew_key]["status"] = "执行中"

        self._set_status(
            self.current_task_id or "执行中",
            curve_name,
            "启动中",
            f"{curve['total']}分钟",
            "监测中",
            TXT_WARN,
        )
        self._log_message(f"\n===== 启动 {curve_name} =====", "success")
        beep_1_short()

        numeric_total = sum(v for _, v in curve["steps"] if isinstance(v, (int, float)))
        elapsed = 0

        for idx, (step_name, step_time) in enumerate(curve["steps"]):
            if not self.running:
                self._log_message("❌ 煎煮流程已停止。", "error")
                if self.current_record:
                    self.current_record[brew_key]["status"] = "手动停止"
                self._finish_record("手动停止")
                self._set_status(self.current_task_id or "已停止", curve_name, "已停止", "-", "人工终止", TXT_DANGER)
                return

            self._append_step_record(brew_key, step_name, step_time)
            remain = "-"
            if isinstance(step_time, (int, float)) and numeric_total:
                remain_value = max(numeric_total - elapsed - step_time, 0)
                remain = f"{round(remain_value, 1)}分钟"

            self._set_status(
                self.current_task_id or "执行中",
                curve_name,
                step_name,
                remain,
                "运行正常",
                TXT_OK,
            )

            if step_time == "动态":
                self._simulate_boil()
            else:
                self._log_message(f"阶段 {idx + 1}：{step_name} / {step_time} 分钟")
                if "先煎" in step_name and idx == 1:
                    self._log_message("⚠️ 先煎阶段执行中，结束后请投入剩余群药。", "warning")
                    time.sleep(step_time * 0.1)
                    self._log_message(f"⏰ {step_name}已结束，请立即投入剩余药材并继续复沸。", "warning")
                    beep_3_long()
                    self._show_message("warning", "投料提醒", f"{step_name}已结束，请立即投入剩余药材。")
                elif "后下" in step_name:
                    self._log_message("⏰ 检测到后下节点，请立即投入后下药。", "warning")
                    beep_3_long()
                    self._show_message("warning", "后下提醒", "请立即投入后下药。")
                    time.sleep(step_time * 0.1)
                else:
                    time.sleep(step_time * 0.1)
                elapsed += step_time if isinstance(step_time, (int, float)) else 0

        if self.current_record:
            self.current_record[brew_key]["finished_at"] = now_text()
            self.current_record[brew_key]["status"] = "已完成"

        self._log_message(f"✅ {curve_name} 执行完成。", "success")
        beep_2_short()
        self.running = False

        if is_custom:
            self._set_status(self.current_task_id or "待机", curve_name, "自定义完成", "0分钟", "记录已生成", TXT_OK)
            self._finish_record("自定义流程完成")
            self._show_message("info", "流程完成", "自定义流程已完成，已生成记录。")
        elif brew_key == "first_decoction":
            self._set_status(self.current_task_id or "待机", curve_name, "首煎完成", "待二煎", "等待人工确认", TXT_WARN)
            self._save_partial_record("首煎完成，待二煎")
            self._show_message("info", "首煎完成", "首煎已完成，可按需启动二煎。")
        else:
            self._set_status(self.current_task_id or "待机", curve_name, "二煎完成", "0分钟", "记录已生成", TXT_OK)
            self._finish_record("首煎与二煎均完成")
            self._show_message("info", "流程完成", "二煎已完成，已生成完整煎煮记录。")

    def start_decoction(self, prescription_name, herb_text):
        if self.running:
            messagebox.showwarning("警告", "当前已有煎煮任务正在进行。")
            return

        try:
            plan = self._build_plan(prescription_name, herb_text)
        except ValueError as exc:
            messagebox.showwarning("警告", str(exc))
            return

        self.current_plan = plan
        self.current_curve = plan["curve_key"]
        self.current_task_id = plan["task_id"]
        self.current_record = self._create_record(plan)

        self._render_plan_summary(plan)
        self._set_status(plan["task_id"], plan["curve_name"], "方案已生成", f"{plan['total_time']}分钟", "待启动", TXT_ACCENT)

        self._log_message("\n===== 识别与决策结果 =====", "title")
        self._log_message(f"任务编号：{plan['task_id']}")
        self._log_message(f"匹配曲线：{plan['curve_name']}", "success")
        self._log_message(f"识别标签：{', '.join(plan['tags']) if plan['tags'] else '无特殊标签'}")
        for item in plan["rule_explanations"]:
            self._log_message(f"• {item}")
        for tip in plan["special_tips"]:
            self._log_message(f"⚠️ {tip}", "warning")
        if plan["unknown_herbs"]:
            self._log_message(f"未收录药材：{', '.join(plan['unknown_herbs'])}", "warning")

        if plan["matched_formula"] in SPECIAL_TIPS:
            self._log_message(SPECIAL_TIPS[plan["matched_formula"]], "warning")
            messagebox.showinfo("特殊提示", SPECIAL_TIPS[plan["matched_formula"]])
        elif plan["special_tips"]:
            messagebox.showinfo("识别提示", "\n".join(plan["special_tips"]))

        self.running = True
        threading.Thread(target=self._run_curve_steps, args=(self.current_curve, "first_decoction"), daemon=True).start()

    def start_second_decoction(self):
        if self.running:
            messagebox.showwarning("警告", "当前已有煎煮任务正在进行。")
            return
        if not self.current_record or self.current_record["first_decoction"]["status"] != "已完成":
            messagebox.showwarning("警告", "请先完成首煎，再启动二煎。")
            return

        confirm = messagebox.askyesno("二煎确认", "请确认壶内已加水且准备完毕，是否启动统一二煎曲线？")
        if not confirm:
            return

        self.running = True
        threading.Thread(target=self._run_curve_steps, args=("G", "second_decoction"), daemon=True).start()

    def start_custom_curve(self):
        if self.running:
            messagebox.showwarning("警告", "当前已有煎煮任务正在进行。")
            return

        self._log_message("\n===== 进入用户自定义模式 =====", "title")
        steps = []
        total_time = 0

        segment_count = simpledialog.askinteger("分段设置", "请输入分段数量(1-5)：", minvalue=1, maxvalue=5)
        if not segment_count:
            self._log_message("❌ 已取消自定义模式。", "warning")
            return

        for idx in range(segment_count):
            power = simpledialog.askinteger(
                f"第{idx + 1}段",
                "输入功率(2000=武火 / 800=文火)：",
                minvalue=800,
                maxvalue=2000,
            )
            if not power:
                self._log_message("❌ 已取消自定义模式。", "warning")
                return

            duration = simpledialog.askinteger(f"第{idx + 1}段", "输入时长(分钟)：", minvalue=1, maxvalue=60)
            if not duration:
                self._log_message("❌ 已取消自定义模式。", "warning")
                return

            if power == POWER_WUHUO and duration > 15:
                messagebox.showwarning("安全限制", "连续满功率加热不建议超过15分钟，已自动调整为15分钟。")
                duration = 15

            if total_time + duration > 120:
                messagebox.showwarning("安全限制", "自定义总时长不建议超过120分钟，已自动调整。")
                duration = 120 - total_time
                if duration <= 0:
                    break

            fire_name = "武火" if power == POWER_WUHUO else "文火"
            steps.append((f"{fire_name}({power}W)", duration))
            total_time += duration

        if not steps:
            self._log_message("❌ 未形成有效自定义方案。", "warning")
            return

        CURVES["H"]["steps"] = steps
        CURVES["H"]["total"] = total_time

        task_id = "TASK-" + uuid.uuid4().hex[:8].upper()
        self.current_task_id = task_id
        self.current_curve = "H"
        self.current_plan = {
            "task_id": task_id,
            "curve_name": CURVES["H"]["name"],
            "total_time": total_time,
        }
        self.current_record = {
            "task_id": task_id,
            "prescription_name": "用户自定义煎煮",
            "matched_formula": "无",
            "curve_name": CURVES["H"]["name"],
            "curve_family": "用户自定义曲线",
            "base_curve": "H",
            "tags": ["用户自定义"],
            "recognized_herbs": [],
            "unknown_herbs": [],
            "rule_explanations": ["由用户手动输入功率与时长，系统按自定义方案执行。"],
            "special_tips": [],
            "boil_mode": "自定义模式",
            "safety_rules": SAFETY_RULES,
            "created_at": now_text(),
            "first_decoction": {"started_at": None, "finished_at": None, "steps": [], "status": "未开始"},
            "second_decoction": {"started_at": None, "finished_at": None, "steps": [], "status": "不适用"},
            "final_status": "未完成",
        }

        summary = [
            "用户自定义方案",
            "",
            f"任务编号：{task_id}",
            f"总时长：{total_time} 分钟",
            "方案步骤：",
        ]
        summary.extend([f"  {i + 1}. {name} / {duration}分钟" for i, (name, duration) in enumerate(steps)])
        self._set_result_text("\n".join(summary))

        self._log_message(f"✅ 自定义方案已生成，任务编号：{task_id}", "success")
        self.running = True
        threading.Thread(target=self._run_curve_steps, args=("H", "first_decoction"), daemon=True).start()

    def stop_decoction(self):
        if self.running:
            self.running = False
            self._log_message("❌ 已收到手动停止指令。", "error")


# ===================== UI 构建 =====================
def make_panel(parent, title):
    frame = tk.Frame(parent, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
    title_label = tk.Label(frame, text=title, bg=BG_PANEL, fg=TXT_ACCENT, font=("微软雅黑", 11, "bold"))
    title_label.pack(anchor="w", padx=12, pady=(10, 6))
    return frame


def make_status_card(parent, title, var_name, status_vars, width=20):
    card = tk.Frame(parent, bg=BG_SOFT, highlightbackground=BORDER, highlightthickness=1)
    tk.Label(card, text=title, bg=BG_SOFT, fg=TXT_SUB, font=("微软雅黑", 9)).pack(anchor="w", padx=10, pady=(8, 2))
    label = tk.Label(card, textvariable=status_vars[var_name], bg=BG_SOFT, fg=TXT_MAIN, font=("微软雅黑", 11, "bold"), width=width, anchor="w")
    label.pack(anchor="w", padx=10, pady=(0, 8))
    if var_name == "safety":
        def update_color(*_):
            label.config(fg=status_vars["safety_color"].get())
        status_vars["safety_color"].trace_add("write", update_color)
        update_color()
    return card


def load_preview_image(filename, max_width=330, max_height=190):
    image_path = os.path.join(ASSET_DIR, filename)
    image = tk.PhotoImage(file=image_path)
    scale = max(1, int(max(image.width() / max_width, image.height() / max_height)))
    return image.subsample(scale, scale)


def make_image_preview(parent, title, filename):
    card = tk.Frame(parent, bg=BG_SOFT, highlightbackground=BORDER, highlightthickness=1)
    tk.Label(card, text=title, bg=BG_SOFT, fg=TXT_MAIN, font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(8, 4))
    try:
        image = load_preview_image(filename)
        image_label = tk.Label(card, image=image, bg=BG_SOFT)
        image_label.image = image
        image_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
    except tk.TclError:
        tk.Label(card, text="Image unavailable", bg=BG_SOFT, fg=TXT_SUB, font=("Arial", 10)).pack(padx=10, pady=(0, 10))
    return card


def create_gui():
    root = tk.Tk()
    root.title("AI辅助中药标准化煎煮系统 原型演示版")
    root.geometry("1260x820")
    root.minsize(1260, 820)
    root.config(bg=BG_MAIN)

    status_vars = {
        "task": tk.StringVar(value="待机"),
        "curve": tk.StringVar(value="未生成"),
        "phase": tk.StringVar(value="未开始"),
        "remain": tk.StringVar(value="-"),
        "safety": tk.StringVar(value="演示模式"),
        "safety_color": tk.StringVar(value=TXT_SUB),
    }

    header = tk.Frame(root, bg=BG_MAIN)
    header.pack(fill=tk.X, padx=16, pady=(14, 8))
    tk.Label(header, text="AI辅助中药标准化煎煮系统", bg=BG_MAIN, fg=TXT_MAIN, font=("微软雅黑", 20, "bold")).pack(anchor="w")
    tk.Label(
        header,
        text="支持方剂名称输入、药材清单识别、规则解释、首煎/二煎闭环记录与用户自定义曲线。",
        bg=BG_MAIN,
        fg=TXT_SUB,
        font=("微软雅黑", 10),
    ).pack(anchor="w", pady=(4, 0))

    body = tk.Frame(root, bg=BG_MAIN)
    body.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

    left = tk.Frame(body, bg=BG_MAIN)
    left.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)

    right = tk.Frame(body, bg=BG_MAIN)
    right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(14, 0))

    input_panel = make_panel(left, "输入与控制")
    input_panel.pack(fill=tk.X)

    form = tk.Frame(input_panel, bg=BG_PANEL)
    form.pack(fill=tk.X, padx=12, pady=(0, 12))

    tk.Label(form, text="方剂名称", bg=BG_PANEL, fg=TXT_MAIN, font=("微软雅黑", 10)).grid(row=0, column=0, sticky="e", padx=(0, 10), pady=6)
    pres_entry = tk.Entry(form, width=32, font=("微软雅黑", 10), bg=BG_SOFT, fg=TXT_MAIN, insertbackground=TXT_MAIN, relief=tk.FLAT)
    pres_entry.grid(row=0, column=1, columnspan=3, sticky="we", pady=6)

    tk.Label(form, text="处方药材", bg=BG_PANEL, fg=TXT_MAIN, font=("微软雅黑", 10)).grid(row=1, column=0, sticky="ne", padx=(0, 10), pady=6)
    herb_entry = tk.Text(form, width=42, height=4, font=("微软雅黑", 10), bg=BG_SOFT, fg=TXT_MAIN, insertbackground=TXT_MAIN, relief=tk.FLAT)
    herb_entry.grid(row=1, column=1, columnspan=3, sticky="we", pady=6)

    tk.Label(
        form,
        text="示例：附子, 石决明, 薄荷  或  砂仁, 牡蛎, 钩藤",
        bg=BG_PANEL,
        fg=TXT_SUB,
        font=("微软雅黑", 9),
    ).grid(row=2, column=1, columnspan=3, sticky="w", pady=(0, 8))

    for i in range(4):
        form.grid_columnconfigure(i, weight=1 if i > 0 else 0)

    status_panel = make_panel(left, "运行状态")
    status_panel.pack(fill=tk.X, pady=(14, 0))

    cards = tk.Frame(status_panel, bg=BG_PANEL)
    cards.pack(fill=tk.X, padx=12, pady=(0, 12))

    make_status_card(cards, "任务编号", "task", status_vars, 22).grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
    make_status_card(cards, "当前曲线", "curve", status_vars, 22).grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
    make_status_card(cards, "当前阶段", "phase", status_vars, 22).grid(row=1, column=0, padx=6, pady=6, sticky="nsew")
    make_status_card(cards, "剩余时间", "remain", status_vars, 22).grid(row=1, column=1, padx=6, pady=6, sticky="nsew")
    make_status_card(cards, "安全状态", "safety", status_vars, 48).grid(row=2, column=0, columnspan=2, padx=6, pady=6, sticky="nsew")
    cards.grid_columnconfigure(0, weight=1)
    cards.grid_columnconfigure(1, weight=1)

    tips_panel = make_panel(left, "演示提示")
    tips_panel.pack(fill=tk.BOTH, expand=True, pady=(14, 0))

    tips_text = tk.Text(tips_panel, height=10, bg=BG_PANEL, fg=TXT_SUB, font=("微软雅黑", 9), relief=tk.FLAT, wrap=tk.WORD)
    tips_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
    tips_text.insert(
        tk.END,
        "1. 只输方剂名称，可演示标准方剂库匹配。\n"
        "2. 只输药材清单，可演示药材属性识别与规则引擎。\n"
        "3. 例如输入“附子, 石决明, 薄荷”，可同时触发先煎与后下逻辑。\n"
        "4. 首煎完成后，可继续点击“启动二煎”生成完整闭环记录。\n"
        "5. 所有时间均为演示加速时间，动态沸腾与安全监测为模拟逻辑。\n",
    )
    tips_text.config(state=tk.DISABLED)

    result_panel = make_panel(right, "识别结果与方案说明")
    result_panel.pack(fill=tk.BOTH, expand=False)

    result_text = tk.Text(result_panel, height=20, bg=BG_PANEL, fg=TXT_MAIN, font=("微软雅黑", 10), relief=tk.FLAT, wrap=tk.WORD)
    result_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
    result_text.insert(tk.END, "等待输入处方后生成方案说明。")
    result_text.config(state=tk.DISABLED)

    image_panel = make_panel(right, "项目图示")
    image_panel.pack(fill=tk.X, pady=(14, 0))

    image_grid = tk.Frame(image_panel, bg=BG_PANEL)
    image_grid.pack(fill=tk.X, padx=12, pady=(0, 12))

    make_image_preview(image_grid, "系统总体架构图", "system-architecture.png").grid(row=0, column=0, sticky="nsew", padx=(0, 7))
    make_image_preview(image_grid, "主界面截图", "app-screenshot.png").grid(row=0, column=1, sticky="nsew", padx=(7, 0))
    image_grid.grid_columnconfigure(0, weight=1)
    image_grid.grid_columnconfigure(1, weight=1)

    log_panel = make_panel(right, "运行日志")
    log_panel.pack(fill=tk.BOTH, expand=True, pady=(14, 0))

    log_wrap = tk.Frame(log_panel, bg=BG_PANEL)
    log_wrap.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

    scrollbar = tk.Scrollbar(log_wrap)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    log_text = tk.Text(
        log_wrap,
        wrap=tk.WORD,
        yscrollcommand=scrollbar.set,
        font=("Consolas", 10),
        bg=BG_SOFT,
        fg=TXT_MAIN,
        insertbackground=TXT_MAIN,
        relief=tk.FLAT,
    )
    log_text.pack(fill=tk.BOTH, expand=True)
    scrollbar.config(command=log_text.yview)

    system = DecoctionSystem(root, log_text, result_text, status_vars)
    system._log_message("===== 系统已启动 =====", "title")
    system._log_message("当前版本已支持：方剂库匹配、药材属性识别、规则解释、首煎二煎闭环记录。")
    system._log_message(f"记录输出目录：{RECORD_DIR}")
    system._log_message("说明：动态沸腾感知与安全监测目前为演示模拟模式。")

    btn_bar = tk.Frame(input_panel, bg=BG_PANEL)
    btn_bar.pack(fill=tk.X, padx=12, pady=(0, 12))

    def herb_text_value():
        return herb_entry.get("1.0", tk.END).strip()

    btn_style = {"font": ("微软雅黑", 10, "bold"), "fg": TXT_MAIN, "relief": tk.FLAT, "bd": 0, "padx": 14, "pady": 10}

    tk.Button(
        btn_bar,
        text="AI识别并启动首煎",
        bg="#1F8A4D",
        command=lambda: system.start_decoction(pres_entry.get(), herb_text_value()),
        **btn_style,
    ).pack(side=tk.LEFT, padx=(0, 8))

    tk.Button(
        btn_bar,
        text="启动二煎",
        bg="#2563EB",
        command=system.start_second_decoction,
        **btn_style,
    ).pack(side=tk.LEFT, padx=8)

    tk.Button(
        btn_bar,
        text="用户自定义",
        bg="#D97706",
        command=system.start_custom_curve,
        **btn_style,
    ).pack(side=tk.LEFT, padx=8)

    tk.Button(
        btn_bar,
        text="停止流程",
        bg="#DC2626",
        command=system.stop_decoction,
        **btn_style,
    ).pack(side=tk.LEFT, padx=8)

    footer = tk.Frame(root, bg=BG_MAIN)
    footer.pack(fill=tk.X, padx=16, pady=(0, 10))
    tk.Label(
        footer,
        text="演示说明：本原型已具备可解释规则匹配与结构化记录能力；真实温度、水位、干烧监测可在后续硬件接入后替换模拟模块。",
        bg=BG_MAIN,
        fg=TXT_SUB,
        font=("微软雅黑", 9),
    ).pack(anchor="w")

    root.mainloop()


if __name__ == "__main__":
    create_gui()
