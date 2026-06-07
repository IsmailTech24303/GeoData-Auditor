# GeoData-Auditor
CBS/haritacılık iş akışları için Streamlit tabanlı koordinat kalite kontrol aracı. CAD öncesi eksik veri, mükerrer kayıt, isim çakışması ve basamak sapmalarını denetler. Akıllı alfa-nümerik nokta sıralama, dinamik kolon eşleştirme ve indirilebilir CSV hata raporu desteği sunar.
# GeoCoordinate-Validator 📊🗺️

**GeoCoordinate-Validator** is a Streamlit-based Excel coordinate quality control tool built for GIS, geomatics, and surveying workflows.  
It helps detect data issues in coordinate tables before importing them into CAD software such as AutoCAD or Netcad.

---

## 🚀 Key Features

### Excel Coordinate Validation
- Upload `.xlsx` files and inspect coordinate tables directly in the browser.
- Map columns manually to:
  - Point ID / Point Name
  - X (Northing)
  - Y (Easting)
  - Z (Elevation)

### Automated Data Checks
- **Missing Value Detection**  
  Finds rows with incomplete coordinate or point information.

- **Numeric Validation**  
  Detects values that are not valid numbers.

- **Exact Duplicate Detection**  
  Flags rows that are repeated exactly.

- **Name-Coordinate Conflict Detection**  
  Detects cases where the same point name appears with different coordinates.

- **Digit-Length Anomaly Detection**  
  Compares coordinate digit lengths against the most common pattern in the dataset and flags suspicious entries.

### Sorting and Review
- Built-in sorting support for point naming patterns such as:
  - `P1`, `P2`, `P10`
  - `N1`, `N2`, `N10`
- Preserves the original row order when sorting is disabled.

### Export
- Export detected issues as a **CSV error report**
- Review suspicious rows before CAD or GIS import

---

## 🛠 Tech Stack

- **Frontend / UI:** Streamlit
- **Data Processing:** Pandas
- **File Handling:** OpenPyXL
- **Pattern Matching:** Python `re`

---

## 📦 Installation

### 1) Clone the Repository
```bash
git clone https://github.com/IsmailTech24303/GeoCoordinate-Validator.git
cd GeoCoordinate-Validator
