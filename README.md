# Association Mining Web Application

A Python-based web application for discovering product associations in sales transactions using the **Apriori algorithm** (Market Basket Analysis).

## 📋 Features

✅ **CSV Data Upload** - Process transaction data in CSV format  
✅ **Apriori Algorithm** - Discover frequent itemsets and association rules  
✅ **Interactive Analysis** - Configurable minimum support, confidence, and lift parameters  
✅ **Visualizations** - Charts for support, confidence, lift distributions  
✅ **Recommendations** - Generate product recommendations based on purchase history  
✅ **Export Results** - Download association rules as CSV  
✅ **Jupyter Notebook** - Complete analysis notebook for learning and exploration  

## 🗂️ Project Structure

```
association-mining/
├── Association_Mining.ipynb      # Main Jupyter Notebook (START HERE!)
├── app.py                         # Flask web server
├── data_processor.py              # CSV data processing
├── association_miner.py           # Apriori mining algorithm
├── cli.py                         # Command-line interface
├── requirements.txt               # Python dependencies
├── sample_data.csv                # Sample transaction data
└── README.md                      # This file
```

## 🚀 Quick Start

### Option 1: Jupyter Notebook (Recommended for Learning)

```bash
# Install dependencies
pip install -r requirements.txt

# Start Jupyter
jupyter notebook

# Open Association_Mining.ipynb and run cells
```

### Option 2: Command-Line Tool

```bash
# Install dependencies
pip install -r requirements.txt

# Analyze your CSV
python cli.py -f your_data.csv -s 0.05 -c 0.6 --export results.csv

# Options:
# -f, --file        CSV file path (required)
# -s, --support     Min support threshold (default: 0.05)
# -c, --confidence  Min confidence threshold (default: 0.6)
# -l, --lift        Min lift threshold (default: 1.0)
# --export          Export results to CSV
# --stats           Show stats only
# --item            Filter rules by item
# --recommend       Get recommendations for items
```

**Example:**
```bash
python cli.py -f sales_data.csv -s 0.1 -c 0.7 -l 1.2 --export rules.csv
```

### Option 3: Web Server

```bash
# Install dependencies
pip install -r requirements.txt

# Start Flask server
python app.py

# Visit http://localhost:5000
```

## 📊 Data Format

Your CSV must have at least 2 columns:

```csv
TransactionID,Item
T001,Milk
T001,Bread
T001,Butter
T002,Milk
T002,Cheese
T003,Bread
T003,Butter
```

**Requirements:**
- First column: Transaction ID (unique identifier)
- Second column: Item/Product description
- UTF-8 encoding
- Max 50MB file size

## 📚 Understanding the Metrics

| Metric | Meaning | Interpretation |
|--------|---------|-----------------|
| **Support** | Frequency of itemset in dataset | 5% = appears in 5% of transactions |
| **Confidence** | P(B\|A) - If A bought, % chance B bought | 80% = 80% of A buyers also buy B |
| **Lift** | How much more likely together | 2.5 = 2.5x more likely to buy together |
| **Leverage** | Difference from independence | 0.05 = 5% above random |

### Example Rule:
```
{Milk, Bread} → {Butter}
- Support: 0.10 (appears in 10% of transactions)
- Confidence: 0.85 (85% of Milk+Bread buyers also buy Butter)
- Lift: 2.1 (2.1x more likely to buy together than randomly)
```

## 🎯 Parameter Tuning

### Getting No Rules?
- ↓ Decrease `min_support` (e.g., 0.05 → 0.02)
- ↓ Decrease `min_confidence` (e.g., 0.6 → 0.3)

### Too Many Rules?
- ↑ Increase `min_support` (e.g., 0.05 → 0.2)
- ↑ Increase `min_confidence` (e.g., 0.6 → 0.9)
- ↑ Increase `min_lift` (e.g., 1.0 → 2.0)

### Want More Interesting Rules?
- ↑ Increase `min_lift` (find surprising patterns)
- ↑ Increase `min_confidence` (find strong associations)

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- pandas - Data processing
- numpy - Numerical computing
- mlxtend - Apriori & association rules
- matplotlib - Visualization
- seaborn - Statistical graphics
- Flask - Web framework (optional)
- Flask-CORS - CORS support (optional)

## 📖 Usage Guide

### 1. Prepare Your Data
- Create CSV with TransactionID and Item columns
- Ensure UTF-8 encoding
- Clean data (remove blanks, duplicates)

### 2. Run Analysis
```bash
python cli.py -f your_data.csv -s 0.1 -c 0.6
```

### 3. Interpret Results
- High confidence = Strong associations
- High lift = Surprising patterns
- High support = Frequent patterns

### 4. Take Action
- Create product bundles
- Optimize store layouts
- Improve recommendation systems
- Design marketing strategies

## 💡 Use Cases

1. **Retail** - Product bundling, cross-selling strategies
2. **E-commerce** - Product recommendations
3. **Grocery** - Store layout optimization
4. **Healthcare** - Drug interactions
5. **Marketing** - Campaign targeting

## 📁 File Descriptions

### Association_Mining.ipynb
Complete Jupyter notebook with:
- Data loading & validation
- Statistical analysis
- Association mining
- Visualizations (4 charts)
- Product recommendations
- Parameter tuning guide

### app.py
Flask REST API with endpoints:
- `POST /upload` - Upload CSV
- `POST /analyze` - Run mining
- `GET /results` - Get rules
- `GET /export` - Download CSV
- `GET /stats` - Dataset statistics

### data_processor.py
Handles:
- CSV loading & validation
- Data cleaning
- Transaction preparation
- Statistics calculation

### association_miner.py
Implements:
- Apriori algorithm
- Association rule generation
- Results formatting
- Recommendations

### cli.py
Command-line interface for:
- Local analysis
- Parameter testing
- Batch processing
- Results export

## 🐛 Troubleshooting

### Issue: ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Issue: No Rules Found
- Lower `min_support` value
- Lower `min_confidence` value
- Check data quality

### Issue: Too Many Rules
- Increase `min_support` value
- Increase `min_confidence` value
- Increase `min_lift` value

### Issue: Memory Error (Large Files)
- Reduce file size or filter data
- Increase available RAM
- Lower `min_support` threshold

## 📈 Example Workflow

```python
# 1. Load data
processor = DataProcessor()
data = processor.load_data('sales.csv')

# 2. Run mining
miner = AssociationMiner(min_support=0.05, min_confidence=0.6)
rules = miner.mine(data)

# 3. Get recommendations
customer_items = ['Milk', 'Bread']
recommendations = miner.generate_recommendations(customer_items)

# 4. Export results
import pandas as pd
df = pd.DataFrame(rules)
df.to_csv('results.csv', index=False)
```

## 🎓 Learning Resources

**What is Association Mining?**
Market Basket Analysis discovers relationships between items in transactions. The Apriori algorithm finds frequently co-purchased items and creates rules predicting purchases.

**Key Concepts:**
- Itemset: Collection of items
- Frequent Itemset: Appears in ≥ min_support% of transactions
- Association Rule: A → B (if buy A, likely to buy B)
- Metrics: Support, Confidence, Lift, Leverage

## 📝 License

MIT License - Free to use for personal and commercial projects

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest improvements
- Submit pull requests
- Share insights

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review example notebooks
3. Open an issue on GitHub

---

**Happy Mining! 🎯**

Start with `Association_Mining.ipynb` for guided learning and exploration.
