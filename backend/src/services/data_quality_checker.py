import pandas as pd
from datetime import datetime
def validate_completeness(g_dataset: pd.DataFrame, g_mandatory_fields: list) -> dict:
    g_critical_threshold = 0.05
    g_warning_threshold = 0.01
    g_results = {}
    for g_field in g_mandatory_fields:
        if g_field not in g_dataset.columns:
            g_results[g_field] = {
                "status": "error",
                "message": f"字段 {g_field} 未在数据集中定义"
            }
            continue
        g_null_count = g_dataset[g_field].isnull().sum()
        g_total_rows = len(g_dataset)
        g_null_ratio = g_null_count / g_total_rows
        if g_null_count == 0:
            g_results[g_field] = {"status": "success", "null_count": 0}
        elif g_null_ratio > g_critical_threshold:
            g_results[g_field] = {
                "status": "critical",
                "null_count": g_null_count,
                "null_ratio": round(g_null_ratio * 100, 2),
                "message": f"字段 {g_field} 缺失率超阈值({g_critical_threshold*100}%)"
            }
        elif g_null_ratio > g_warning_threshold:
            g_results[g_field] = {
                "status": "warning",
                "null_count": g_null_count,
                "null_ratio": round(g_null_ratio * 100, 2),
                "message": f"字段 {g_field} 存在少量缺失"
            }
        else:
            g_results[g_field] = {
                "status": "success",
                "null_count": g_null_count,
                "null_ratio": round(g_null_ratio * 100, 2)
            }
    return {"completeness_results": g_results}
def validate_consistency(g_dataset: pd.DataFrame, g_rules: dict) -> dict:
    g_validation_results = {}
    for g_field, g_rule in g_rules.items():
        if g_field not in g_dataset.columns:
            g_validation_results[g_field] = {
                "status": "error",
                "message": f"字段 {g_field} 未在数据集中定义"
            }
            continue
        if g_rule["type"] == "datetime":
            g_format = g_rule.get("format", "%Y-%m-%d")
            g_min_date = g_rule.get("min_date")
            g_max_date = g_rule.get("max_date")
            g_invalid_entries = []
            for g_idx, g_val in enumerate(g_dataset[g_field]):
                try:
                    g_parsed = pd.to_datetime(g_val, format=g_format)
                    if g_min_date and g_parsed < pd.to_datetime(g_min_date):
                        g_invalid_entries.append((g_idx, g_val))
                    elif g_max_date and g_parsed > pd.to_datetime(g_max_date):
                        g_invalid_entries.append((g_idx, g_val))
                except Exception:
                    g_invalid_entries.append((g_idx, g_val))
            if g_invalid_entries:
                g_validation_results[g_field] = {
                    "status": "error",
                    "invalid_count": len(g_invalid_entries),
                    "examples": [g_val for _, g_val in g_invalid_entries[:3]],
                    "message": f"字段 {g_field} 日期格式或范围无效"
                }
            else:
                g_validation_results[g_field] = {"status": "success"}
        elif g_rule["type"] == "numeric":
            g_min_val = g_rule.get("min_value")
            g_max_val = g_rule.get("max_value")
            g_numerics = pd.to_numeric(g_dataset[g_field], errors="coerce")
            g_invalid_mask = (
                g_numerics.isnull() |
                (g_min_val is not None and g_numerics < g_min_val) |
                (g_max_val is not None and g_numerics > g_max_val)
            )
            g_invalid_indices = g_dataset[g_invalid_mask].index.tolist()
            if g_invalid_indices:
                g_validation_results[g_field] = {
                    "status": "error",
                    "invalid_count": len(g_invalid_indices),
                    "examples": g_dataset[g_field].iloc[g_invalid_indices[:3]].tolist(),
                    "message": f"字段 {g_field} 数值超出范围"
                }
            else:
                g_validation_results[g_field] = {"status": "success"}
        elif g_rule["type"] == "enum":
            g_allowed = g_rule["allowed_values"]
            g_invalid_vals = g_dataset[~g_dataset[g_field].isin(g_allowed)][g_field].tolist()
            if g_invalid_vals:
                g_validation_results[g_field] = {
                    "status": "error",
                    "invalid_count": len(g_invalid_vals),
                    "examples": g_invalid_vals[:3],
                    "message": f"字段 {g_field} 包含非法枚举值"
                }
            else:
                g_validation_results[g_field] = {"status": "success"}
    return {"consistency_results": g_validation_results}
def validate_uniqueness(g_dataset: pd.DataFrame, g_constraints: list) -> dict:
    g_results = {}
    for g_constraint in g_constraints:
        if isinstance(g_constraint, str):
            g_fields = [g_constraint]
        else:
            g_fields = g_constraint
        g_missing_fields = [f for f in g_fields if f not in g_dataset.columns]
        if g_missing_fields:
            g_key = ", ".join(g_fields)
            g_results[g_key] = {
                "status": "error",
                "message": f"字段 {', '.join(g_missing_fields)} 未定义"
            }
            continue
        g_dup_mask = g_dataset.duplicated(subset=g_fields, keep=False)
        g_dup_count = g_dup_mask.sum()
        if g_dup_count > 0:
            g_sample = g_dataset[g_dup_mask][g_fields].head(3).values.tolist()
            g_key = ", ".join(g_fields)
            g_results[g_key] = {
                "status": "error",
                "duplicate_count": g_dup_count,
                "duplicate_samples": g_sample,
                "message": f"联合约束 {g_key} 存在重复"
            }
        else:
            g_key = ", ".join(g_fields)
            g_results[g_key] = {"status": "success"}
    return {"uniqueness_results": g_results}
def run_data_quality_checks(g_data: pd.DataFrame, g_config: dict) -> dict:
    g_completeness = validate_completeness(g_data, g_config.get("mandatory_fields", []))
    g_consistency = validate_consistency(g_data, g_config.get("consistency_rules", {}))
    g_uniqueness = validate_uniqueness(g_data, g_config.get("unique_constraints", []))
    return {
        "completeness": g_completeness,
        "consistency": g_consistency,
        "uniqueness": g_uniqueness,
        "summary": {
            "total_errors": sum(
                1 for res in [g_completeness, g_consistency, g_uniqueness]
                for field, val in res.items() if val.get("status") == "error"
            ),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }