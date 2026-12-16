import time, json
t0 = time.time()
import akshare as ak
# 新浪源沪深300（东财源被 push2 IP 限流时 的多源冗余验证）
df = ak.stock_zh_index_daily(symbol="sh000300")
print(f"新浪源 rows={len(df)} cols={list(df.columns)}")
print(df.tail(3).to_string())
ok = len(df) > 2500
print("AK_DAY1_SINA_RESULT:", "PASS" if ok else "FAIL", json.dumps({"rows": len(df), "secs": round(time.time() - t0, 1)}))
