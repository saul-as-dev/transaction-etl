
# ============================================================================
# 			God


## Hi Lead Data engineer

*I'm Saul, the junior on the transactions pipeline.*

### Before I ask questions, here's is what I've done:
1. **Profiled the data** - Found type mismatches and 1 businessrules violations, errors by the region [Central] 
2. **study standards** - Read about medalion architecture, Decimal for currency
3. **Taked to Maria** - Got team standards for error handeling and modules
4. **set up my enviroment** - pytest, pathlib, logging configured, metrics valuation from cleaning

### What I'd like to validate with you: 

**Architecture understanding**
- Bronze (raw) -> Silver (Cleaned) -> Gold (aggregated)
- We could Bronze(raw) -> Silver(precessed) -> (aggregate)
- Is this correct for our team?

**Data source acces:**
- I have a sample file in 'sources/data_source/'
- Do we have a connection to production source, or shoul i workwith these samplefirst?

**Quarentine location:**
- Maria said to ask you: Where shoul bad records go? 
- I'am assuming 'data/quarentine/' -correct?
- What format should we store in the quarentine as the same as the raw? 

**Common utilities:**
- Maria mentioned a 'common/' module
- Is ther documentation or should i study an existing pipeline?

### What i can provide:
- Data profile report (1000 rows, 11 columns)
- Sample of data quality issues found
- metrics, data processed [1000], data clean[807], bad data[193], common errors [and error region been Central]
- My proposed module, is to aggregate Cetral region to the list of regions.

### My ask:
Can you comfirm:
1. My architecture understanding is correct?
2. Where to store quarentine records
3. Wich existing pipelines best matches what we're building


*I've schedule time with maria for design review after I hear from you.*

*Thanks for your guidance.*





