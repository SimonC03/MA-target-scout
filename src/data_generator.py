import pandas as pd
import numpy as np
from faker import Faker
import random
import os

# Sätt en "seed" så att vi får samma fiktiva data varje gång
fake = Faker('sv_SE')
Faker.seed(42)
np.random.seed(42)

def generate_synthetic_companies(num_companies=1000):
    print(f"Genererar {num_companies} fiktiva bolag...")
    
    data = []
    target_industries = ['Industrial Automation', 'Flow Technology', 'Energy & Water', 'Electrification']
    non_target_industries = ['SaaS Software', 'E-commerce', 'Healthcare', 'Restaurant Chain', 'Real Estate']
    
    for _ in range(num_companies):
        company_name = fake.company()
        
        is_target_industry = random.choice([True, False])
        if is_target_industry:
            industry = random.choice(target_industries)
            description = f"Vi är specialister inom {industry.lower()}. " + fake.catch_phrase()
        else:
            industry = random.choice(non_target_industries)
            description = f"Ledande aktör inom {industry.lower()}. " + fake.catch_phrase()

        revenue_msek = round(np.random.uniform(10, 500), 1)
        ebitda_margin = round(np.random.uniform(-0.10, 0.35), 3)
        growth_rate = round(np.random.uniform(-0.20, 0.50), 3)
        
        # Facit: Är detta en bra M&A-kandidat? (Rätt bransch, >40 MSEK omsättning, >8% marginal)
        is_good_target = 1 if (is_target_industry and revenue_msek > 40 and ebitda_margin > 0.08) else 0
            
        data.append({
            'Company_Name': company_name,
            'Industry': industry,
            'Description': description,
            'Revenue_MSEK': revenue_msek,
            'EBITDA_Margin': ebitda_margin,
            'Growth_Rate': growth_rate,
            'Is_Target': is_good_target
        })
        
    df = pd.DataFrame(data)
    
    # Se till att mappen finns och spara datan
    os.makedirs('data/raw', exist_ok=True)
    file_path = 'data/raw/synthetic_companies.csv'
    df.to_csv(file_path, index=False)
    
    print(f"Data sparad till: {file_path}")
    print(f"Antal perfekta M&A-kandidater (1) i datan: {df['Is_Target'].sum()} st")

if __name__ == "__main__":
    generate_synthetic_companies()