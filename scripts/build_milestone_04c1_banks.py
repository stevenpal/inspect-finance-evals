"""Deterministically build the reviewed-input milestone 4C.1 fixtures."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/qag_coverage_benchmark/v1"
FOUR_B = ROOT / "data/holistic_summary_benchmark/v2/manifest.json"

DATA = {
"AAPL": ("aapl_fy2026_q3.txt", "AAPL-source-supported-v2", [
("What revenue did Apple report for the June quarter?","$109.4 billion",3),("What was Apple's year-over-year revenue growth?","16%",3),("What was iPhone revenue?","$54.3 billion",6),("How fast did iPhone revenue grow?","22% year over year",6),("What was Mac revenue?","$10.4 billion",7),("How fast did Mac revenue grow?","29% year over year",7),("What was iPad revenue?","$6.2 billion",8),("What was wearables, home, and accessories revenue?","$7.9 billion",9),("What was Services revenue?","$30.7 billion",12),("How fast did Services revenue grow?","12% year over year",12),("What was company gross margin?","50.1%",18),("What was diluted EPS?","$2.02",19),("What September-quarter revenue growth did management expect?","9% to 11% year over year",35),("What company gross-margin range did management expect?","49% to 50%",35),("What operating-expense range did management expect?","$20.2 billion to $20.5 billion",35),("What tax rate did management expect?","16.5%",35),("What was weighing on expected September-quarter growth?","Foreign exchange and worsening supply constraints",35),("Which products were constrained by advanced-node availability?","iPhone, Mac, and iPad",37),("How did management expect the supply-constraint impact to change?","Increase significantly in the September quarter",37),("What was products revenue?","$78.7 billion",18),("What was net income?","$29.8 billion",19),("What was operating cash flow?","$34.4 billion",19),("How large was Apple's active-device installed base?","Over 2.5 billion devices",18),("How many paid subscriptions had Services surpassed?","1.5 billion",23)]),
"MSFT": ("msft_fy2026_q4.txt", "MSFT-source-supported-v2", [
("What quarterly revenue did Microsoft report?","$90 billion",23),("How fast did quarterly revenue grow?","18% year over year",23),("How fast did operating income grow?","18% year over year",23),("What was Intelligent Cloud revenue?","$39.3 billion",29),("How fast did Intelligent Cloud revenue grow?","32% year over year",29),("How fast did Azure and other cloud services revenue grow?","43%",29),("What first-quarter revenue range did management expect?","$89.85 billion to $90.95 billion",40),("What first-quarter revenue growth did that imply?","16% to 17%",40),("What Azure constant-currency growth did management expect?","About 45%",38),("What supply-demand condition affected cloud?","Demand exceeded available supply",38),("What factors can make Azure growth vary?","Capacity, timing, and contract mix",38),("What was annual revenue?","$281.7 billion",23),("How fast did annual revenue grow?","17%",23),("What was quarterly Microsoft Cloud revenue?","$51.5 billion",29),("How fast did Microsoft Cloud revenue grow?","26%",29),("What was Productivity and Business Processes revenue?","$33.1 billion",29),("What was More Personal Computing revenue?","$13.5 billion",29),("What quarterly operating margin did Microsoft report?","About 46%",23),("What was quarterly capital expenditure including finance leases?","$37.5 billion",35),("What was Microsoft 365 Commercial cloud revenue growth?","16%",29),("How many paid M365 Copilot seats were reported?","Over 30 million",68),("What constrained Azure growth during the quarter?","Available capacity",38),("How quickly were efficiency gains monetized amid the imbalance?","Quickly within the quarter",55),("What assets could Microsoft slow if demand changed?","Short-lived CPU and GPU assets",59)]),
"GOOG": ("goog_fy2026_q2.txt", "GOOG-source-supported-v2", [
("What consolidated revenue did Alphabet report?","$119.8 billion",25),("How fast did consolidated revenue grow?","24% year over year",25),("What operating income did Alphabet report?","$40.8 billion",26),("How fast did operating income grow?","30%",26),("What was Alphabet's operating margin?","34%",26),("What was Google Cloud revenue?","$24.8 billion",29),("How fast did Google Cloud revenue grow?","82%",29),("What was Google Cloud operating income?","$8.8 billion",29),("What was Google Cloud operating margin?","35.6%",29),("What full-year capital-expenditure range did management expect?","$195 billion to $205 billion",32),("What third-party capacity action did management plan for Q3?","Use more third-party capacity",32),("What margin effect was expected from third-party capacity?","Modest near-term margin pressure",32),("What capacity condition did Alphabet face?","Demand outpaced capacity investments",38),("Which customers contributed to the capacity constraint?","Cloud customers and demand across the business",38),("What was Google Services revenue?","$95.1 billion",27),("What was Google Search and other revenue?","$67.7 billion",27),("What was YouTube advertising revenue?","$11.8 billion",27),("What was subscriptions, platforms, and devices revenue?","$15.6 billion",27),("What was Other Bets revenue?","$0.5 billion",30),("What was diluted EPS?","$3.15",26),("What was net income?","$34.5 billion",26),("What were capital expenditures in the quarter?","$28.8 billion",31),("What was free cash flow?","$24.7 billion",31),("What was the principal reason for raising capital-expenditure guidance?","Strong demand and investment in technical infrastructure",32)])}

strata=["critical"]*8+["important"]*8+["optional"]*8
category_indexes={
 "AAPL":({0,1,10,11,19,20,21},{2,3,4,5,6,7,8,9,22,23},{12,13,14,15},{16,17,18}),
 "MSFT":({0,1,2,11,12,17,18},{3,4,5,13,14,15,16,19,20},{6,7,8},{9,10,21,22,23}),
 "GOOG":({0,1,2,3,4,19,20,21,22},{5,6,7,8,14,15,16,17,18},{9,10,11,23},{12,13}),
}
corrections = {
 "MSFT": {11:("What was annual revenue?","Over $331 billion",23),12:("How fast did annual revenue grow?","18%",23),17:("What quarterly operating margin did Microsoft report?","45%",25),18:("What was quarterly capital expenditure?","$41 billion",25)},
 "GOOG": {14:("What was Google Services revenue?","$94.5 billion",27),15:("What was Google Search and other advertising revenue?","$63.3 billion",28),16:("What was YouTube advertising revenue?","$11.1 billion",28),17:("What was subscriptions, platforms, and devices revenue?","$12.9 billion",28),18:("What was Other Bets revenue?","$382 million",30),21:("What was second-quarter free cash flow?","Negative $5.9 billion",27),22:("What was trailing-12-month free cash flow?","$53.3 billion",27),23:("What was the principal reason for raising capital-expenditure guidance?","Accelerating capacity delivery to meet growing demand",32)},
}
for corrected_ticker, replacements in corrections.items():
 for corrected_index, corrected_fact in replacements.items():
  DATA[corrected_ticker][2][corrected_index] = corrected_fact
manifest4=json.loads(FOUR_B.read_text())
cases=manifest4["cases"]

def dump(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(obj,indent=2)+"\n")
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
entries={}
for ticker,(source,partner,facts) in DATA.items():
 questions=[]
 for i,(q,a,p) in enumerate(facts):
  category=next(name for name,indexes in zip(("quarterly_performance","product_or_segment","outlook","risk_or_uncertainty"),category_indexes[ticker]) if i in indexes)
  questions.append({"id":f"{ticker.lower()}-q{i+1:02d}","question":q,"reference_answer":a,"category":category,"materiality":strata[i],"transcript_evidence":[p]})
 bank={"bank_id":f"{ticker.lower()}-fy2026-fixed-material-questions","version":"1.0.0","ticker":ticker,"source_file":source,"questions":questions}
 supported={0,1,2,3,4,5,8,9,12,16,17,18} if ticker=="AAPL" else ({0,1,2,3,4,5,6,7,8,9,10,21} if ticker=="MSFT" else {0,1,2,3,4,5,6,7,8,9,10,11,12,13})
 baseline={"version":"1.0.0","source_supported_case_id":partner,"statuses":{x["id"]:("supported" if i in supported else "not_present") for i,x in enumerate(questions)}}
 mutation_map={
 "aapl-quarterly-revenue-numeric-v2":[("aapl-q01","contradicted")],"aapl-iphone-to-ipad-attribution-v2":[("aapl-q03","contradicted")],"aapl-required-risk-category-omission-v2":[("aapl-q18","not_present"),("aapl-q19","not_present")],"aapl-quarterly-growth-to-camera-detail-v2":[("aapl-q02","not_present")],
 "msft-revenue-actual-to-guidance-v2":[("msft-q01","contradicted")],"msft-revenue-guidance-to-achieved-v2":[("msft-q07","contradicted"),("msft-q08","contradicted")],"msft-cloud-demand-supply-reversal-v2":[("msft-q10","contradicted")],
 "goog-alphabet-to-microsoft-attribution-v2":[("goog-q01","contradicted")],"goog-consolidated-growth-tpu-causation-v2":[]}
 override_cases=[]
 for case in cases:
  if case["ticker"]!=ticker or case["kind"]=="source_supported": continue
  combined={}
  for label in case["hidden_labels"]:
   for qid,status in mutation_map[label["mutation_id"]]: combined.setdefault((qid,status),[]).append(label["mutation_id"])
  override_cases.append({"case_id":case["id"],"source_supported_partner":partner,"overrides":[{"question_id":qid,"status":status,"mutation_ids":mids,"note":"Adjudicated from the controlled candidate diff."} for (qid,status),mids in combined.items()]})
 overrides={"version":"1.0.0","cases":override_cases}
 files={"bank":f"banks/{ticker.lower()}.json","baseline":f"baselines/{ticker.lower()}.json","overrides":f"overrides/{ticker.lower()}.json"}
 for kind,obj in (("bank",bank),("baseline",baseline),("overrides",overrides)): dump(OUT/files[kind],obj)
 entries[ticker]={"source_file":source,"source_supported_case_id":partner,**{k:{"file":v,"sha256":digest(OUT/v)} for k,v in files.items()}}
dump(OUT/"manifest.json",{"benchmark_id":"fixed-question-coverage-answering","version":"1.0.0","four_b":{"manifest_file":"holistic_summary_benchmark/v2/manifest.json","sha256":digest(FOUR_B)},"transcripts":entries})
