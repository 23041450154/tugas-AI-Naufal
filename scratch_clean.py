import re

def remove_emojis(text):
    # Regex for common emojis found in the file
    emoji_pattern = re.compile(
        u"(\ud83d[\ude00-\ude4f])|"  # emoticons
        u"(\ud83c[\udf00-\uffff])|"  # symbols & pictographs (1 of 2)
        u"(\ud83d[\u0000-\uddff])|"  # symbols & pictographs (2 of 2)
        u"(\ud83d[\ude80-\udeff])|"  # transport & map symbols
        u"(\ud83c[\udde0-\uddff])|"  # flags (iOS)
        u"[\u2600-\u26FF\u2700-\u27BF]"  # miscellaneous symbols
        u"|[\U0001f300-\U0001f64f]" # geometric shapes
        u"|[\U0001f680-\U0001f6ff]"
        u"|[\U0001f1e6-\U0001f1ff]"
        u"|[\U0001f900-\U0001f9ff]"
        u"|[\u2122\u00a9\u00ae]"
        u"|[\u200d\ufe0f]"
    )
    return emoji_pattern.sub(r'', text)

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Custom cleanup for specific emojis I know are in there to be safe
emojis_to_remove = [
    '🎓 ', '🔐 ', '❌ ', 'ℹ️ ', '🏛️ ', '🏫 ', '📚 ', '✅ ', '⚠️ ', '📈 ', '📝 ', '📋 ', '👨‍🏫 ', '💡 ', '✨ ', '📊 ', '🔍 ', '📂 ', '🔬 ', '🔴 ', '🟡 ', '🟢 ', '➡️ ', '📞 ', '📌 ', '🎉 ', '🚪 '
]

for emoji in emojis_to_remove:
    content = content.replace(emoji, '')

# Also remove them without trailing space just in case
emojis_to_remove_nospace = [e.strip() for e in emojis_to_remove]
for emoji in emojis_to_remove_nospace:
    content = content.replace(emoji, '')

# Add Professional CSS
css_addition = """
# Konfigurasi Halaman
st.set_page_config(page_title="Dashboard Prediksi Kelulusan", layout="wide")

# Custom CSS untuk tampilan profesional
st.markdown(\"\"\"
    <style>
    /* Sembunyikan default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Font dan Styling dasar */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    
    /* Styling Card Metrics */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* Header Styling */
    h1, h2, h3 {
        color: #1e3a8a;
    }
    
    /* Styling DataFrame Header */
    thead tr th {
        background-color: #f3f4f6 !important;
        color: #374151 !important;
        font-weight: 600 !important;
    }
    
    /* Tombol Primary */
    .stButton > button[kind="primary"] {
        background-color: #2563eb;
        color: white;
        border-radius: 6px;
        font-weight: 500;
        padding: 0.5rem 1rem;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1d4ed8;
        border-color: #1d4ed8;
    }
    </style>
\"\"\", unsafe_allow_html=True)
"""

content = content.replace('st.set_page_config(page_title="Dashboard Prediksi Kelulusan", page_icon="🎓", layout="wide")', css_addition)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done stripping emojis and adding CSS")
