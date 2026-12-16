import os, json
tok = json.load(open('/home/lwz/.claude/settings.json'))['env']['ANTHROPIC_AUTH_TOKEN']
os.environ.update(OPENAI_API_KEY=tok,
  TRADINGAGENTS_LLM_PROVIDER='openai',
  TRADINGAGENTS_LLM_BACKEND_URL='https://open.bigmodel.cn/api/coding/paas/v4',
  TRADINGAGENTS_DEEP_THINK_LLM='glm-5.3', TRADINGAGENTS_QUICK_THINK_LLM='glm-5.3',
  TRADINGAGENTS_OUTPUT_LANGUAGE='Chinese', TRADINGAGENTS_LLM_MAX_RETRIES='8',
  TRADINGAGENTS_CHECKPOINT_ENABLED='true',
  https_proxy='http://127.0.0.1:7890', no_proxy='open.bigmodel.cn')
from tradingagents.graph.trading_graph import TradingAgentsGraph
ta = TradingAgentsGraph(debug=False)
_, decision = ta.propagate("NVDA", "2026-09-01")
print("=== DECISION ==="); print(decision)
