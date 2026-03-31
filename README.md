# Core Insight Analytics 🔍✨

**Core Insight** is an automated, high-performance Data Science Machine Learning platform built for the web. It is designed to bridge the gap between "Raw Data" and "Actionable Knowledge" by fully automating data preprocessing, intelligent task detection, and presenting complex metrics in a beautiful, interactive analytical dashboard.

![Premium Web UI](https://img.shields.io/badge/UI-Premium_Obsidian_Dark-0d0f17?style=flat-square)  ![Python Flask](https://img.shields.io/badge/Backend-Python_Flask-white?logo=flask&style=flat-square)  ![Scikit-Learn](https://img.shields.io/badge/ML-Scikit_Learn-orange?style=flat-square)

---

## 🌟 Key Features

### 1. Zero-Configuration Preprocessing
Just drag and drop your `.csv` or `.xlsx` files. The engine automatically handles missing value imputation (Means for numerical, Modes for categorical), feature scaling, and category encodings instantly in the background.

### 2. Auto-Detecting Supervised Models
The platform acts as an automated Data Scientist. 
- **Classification Mode:** If your target is clear categories (e.g. Attack Type), it runs models like **Logistic Regression, SVM,** or **Random Forest Classifier** and produces detailed Confusion Matrices.
- **Regression Mode:** If your target is continuous (e.g. affected user counts), it intelligently maps to **Linear Regression, SVR,** or **Random Forest Regressor**, rendering R², MSE, and Actual vs Predicted plots to prevent memory overflow.

### 3. Unsupervised Pattern Discovery
Includes a **K-Means Clustering** visualization tool that utilizes Principal Component Analysis (PCA) to slice multi-dimensional, unlabeled text and numbers into 2D plots for hidden pattern discovery.

### 4. "Obsidian" Glassmorphism Matrix
No boring charts. Core Insight uses a custom Dark Mode framework composed of translucent UI panels (Glassmorphism), dynamic ambient lighting, and sleek execution animations. 

---

## ⚙️ Installation & Usage

### Prerequisites
Make sure you have **Python 3.8+** installed on your machine.

### Setup
1. Clone the repository:
   ```bash
   git clone <your-github-repo-url>
   cd core-insight
   ```

2. Install the necessary dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the Flask Server:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

---

## 🚀 How to use
1. **Deploy**: Drag and drop a raw CSV/Excel dataset.
2. **Inspect**: Review the auto-generated data summary "Constellation" table.
3. **Configure**: Select the target variable you want to predict in the Algorithm matrix.
4. **Execute**: Fire an ML algorithm (Supervised or Unsupervised).
5. **Interpret**: Analyze the performance metrics and visual plots in the results section.

---

*This project was developed as a Data Science Laboratory initiative to demonstrate full-stack integration with Scikit-Learn pipelines.*
