=====================================================================

[recolect as much info as i can 
since i am working with a team of managers and owner i espect i allready can see a 
docs about the pipeline they have strucure after my review of the data.]

=====================================================================
# *Info about the pipeline:*
## About the business Supports:
- Regionals Sales Dashbord: vp of Sales want to see wich regions are underperforming .
- Monthly Financial Reporing: Finance Team needs accurate transaction totals for revenue recognition.
- Customer Purchase History: Marketing wants to identify top customers for loyalty program.
## Business impact:
- If this is pipeline fails or has bad data, Sales moght miss targets or marketing might send wrong offers.
- Accuracy is more important than speed for this one
## Priority:
- Medium priority pipeline.
- Finance reporting is critical (can't be wrong) 
- Dashboard can have slight delays

======================================================================
# *Where to find businness rules*
## Abliable documentation:
- PDF Ducumentation recibed from my PC
- Check page Data Standards-Finance
- Talk with Sarahin Finance - she owns the revenuew recognitions rules

======================================================================
# *Known Busines rules*
## Fields Rules:
- Total must by equal quantity x unit price. > *Finace* - **CRITICAL** 
- Transaction data cannot be in future. > *Operations* - **HIGH** 
- Customer name cannot be empty. > *Sales* - **MEDIUM** 
- Reegion must be one of **North,West,South,East**. > *Sales* - **MEDIUM** 
- Unit price must be > 0. > *Finance* - **CRITICAL** 

- #### Fileds ['transaction_id', 'date', 'timestamp', 'customer', 'product_name', 'category', 'quantity', 'unit_price', 'total_amount', 'region', 'is_valid']

# Data quality: Developing asking to maria an the lead
## Data process
- First a quick shutil to raw.
- Analise data.
- Clean all data by batches this case 100[for development], *1000[for production]*, 10000[Risk if rows grows], 100000[Too risky].
- standarize all data fields.
- take care of missing values.
- document everything with an ingection load with use jsonl format.
- Bad data goes to quarentine.
- Design a sistem alarm that alert when full capasity of the space used for the data.
- agg and busines rules.

# Agragation rules 

======================================================================
# *About the team ruels*
## Working with modules
1. Each file has one responsability
2. Easy to stest (Test each module separately)
3. Easy to reuse (IMport clean_types anywhere)
4. Easy to devug (error tells you wich module)

## Comunication is jey here
- weekly architecture review
- PR templates tha require explainin modules changes
- Shared **common/** for utiles



## **questions for my to ask**
- **Done - look and ask to CRM about why some transactions are flagged by system** 
- **Done - maximum allowed quantity per transaction - check with Sales Ops** 
- **The chunks represent the amount only get by one extranction called in main or a represent a memori performanse in the extraction function for better memori usage**






