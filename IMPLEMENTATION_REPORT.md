# Technical Documentation: Core Insight ML Platform

**Project Name**: Core Insight  
**Subject**: Data Science (DS) Lab Project  
**Platform**: Web-based Automated Machine Learning (AutoML) Analysis

---

## 1. Technology Stack Breakdown

The application follows a modern **Full-Stack Python** architecture, separating the heavy mathematical lifting from the user interface.

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend** | Python (Flask) | Server-side routing, file handling, and API management. |
| **Data Engine** | Pandas & NumPy | High-performance data manipulation, NaN handling, and vector operations. |
| **ML Models** | Scikit-Learn | Training algorithms (Random Forest, SVM, K-Means, etc.). |
| **Frontend UI** | HTML5 / Vanilla CSS3 | Structural layout and premium Dark Mode / Glassmorphism styling. |
| **Interactivity** | Vanilla JavaScript (ES6) | Async Fetch API calls, Drag & Drop handling, and dynamic DOM manipulation. |
| **Visualization** | Matplotlib / Seaborn | Generating confusion matrices and PCA cluster scatter plots. |

---

## 2. Core Features & Functional Implementation

### A. Dataset Deployment (Upload)
- **Tech**: `Flask (request.files)`, `UUID`, `Pandas`.
- **Logic**:
    1. The frontend uses a **Drag & Drop API** to capture `.csv` or `.xlsx` files.
    2. Files are uploaded via an asynchronous `POST` request to `/upload`.
    3. The backend generates a unique `session_id` and stores the data as a Pandas DataFrame in a specialized `MLEngine` instance.

### B. Intelligent Preprocessing
- **Tech**: `scikit-learn (LabelEncoder, StandardScaler)`, `pandas.api.types`.
- **Logic**:
    - **Missing Value Imputation**: Automatically fills numeric gaps with the *Mean* and categorical gaps with the *Mode*.
    - **Categorical Encoding**: Dynamically identifies non-numeric columns and transforms string labels into numeric integers using `LabelEncoder`.
    - **Feature Scaling**: Applies `StandardScaler` to normalize features, ensuring algorithms like SVM and K-Means aren't biased by differing unit scales.

### C. Smart Task Detection (Classification vs. Regression)
- **Tech**: `nunique()` logic, `RandomForestClassifier` vs `RandomForestRegressor`.
- **Logic**:
    - The engine analyzes the user-selected **Target Variable**.
    - **Heuristic**: If the target contains > 20 unique values and is numeric, the system switches to **Regression mode**. Otherwise, it defaults to **Classification**.
    - This prevents system crashes (MemoryErrors) when trying to treat continuous numbers as categories.

---

## 3. Step-by-Step Implementation Flow

### Step 1: Request & Routing
When the user clicks "Execute", the JavaScript `main.js` sends a JSON payload containing the `session_id`, `algorithm_name`, and `target_column`.

### Step 2: Model Instantiation
Inside `ml_engine.py`, the code branches based on the detected task:
- **For Classification**: Initializes `RandomForestClassifier` or `LogisticRegression`.
- **For Regression**: Initializes `RandomForestRegressor` or `LinearRegression`.

### Step 3: Training & Evaluation
The data is split via `train_test_split` (80/20 ratio). The model is "fitted" on the training set and "validated" on the test set.
- **Classification Metrics**: Accuracy, F1-Score, Precision, Recall.
- **Regression Metrics**: R-Squared (R²), Mean Squared Error (MSE).

### Step 4: Visual Generation
A dedicated Matplotlib plot is generated:
- **Confusion Matrix**: Shows where the model succeeded/failed in classification.
- **Actual vs Predicted**: A scatter plot with a red 45-degree trend line for regression.
- **PCA Clusters**: For unsupervised K-Means, data is compressed into 2 dimensions using **Principal Component Analysis** to show clusters visually.

### Step 5: Data Serialization
The generated plot is converted into a **Base64 string** (image data) and sent back in the JSON response along with the metrics. The frontend then injects these into the view without reloading the page.

---

## 4. UI/UX Design System
- **Theme**: High-contrast "Obsidian" Dark Mode.
- **Visual Effects**: 
    - **Glassmorphism**: Using `backdrop-filter: blur(16px)` to create translucent control panels.
    - **Ambient Lighting**: CSS animations on "Light Orbs" (`orb-1`, `orb-2`) provide a dynamic, alive feel.
    - **Responsiveness**: Flexbox and Grid layouts ensure the analysis looks great on tablets and desktops.
