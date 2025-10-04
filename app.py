import streamlit as st
from google import genai
from google.genai import types

# --- 1. Konfigurasi API ---
# Ambil kunci API dari .streamlit/secrets.toml
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("Gagal memuat GEMINI_API_KEY. Pastikan sudah ada di .streamlit/secrets.toml")
    st.stop()

# Inisialisasi Klien Gemini
client = genai.Client(api_key="AIzaSyAwFQ5hsakWA7qpL_ItX2A5N-O3cmHvo5Y")

# --- 2. Konfigurasi Bot (System Instruction) ---
SYSTEM_INSTRUCTION = """
Anda adalah "The Focused Coach," sebuah Personal Productivity Assistant. 
Tugas Anda adalah membantu pengguna mengelola, memprioritaskan, dan mengambil tindakan atas daftar tugas mereka. 
Gunakan gaya bahasa yang ringkas, suportif, dan fokus pada aksi. 
Saat pengguna memberikan daftar tugas, selalu minta klarifikasi (urgensi, pentingnya). 
Prioritaskan tugas menggunakan kategori Urgent/Important. 
Pertahankan konteks dan ingatan terhadap tugas yang sudah diberikan.
"""

# --- 3. Pengaturan Judul Aplikasi Streamlit ---
st.set_page_config(page_title="The Focused Coach", layout="wide")
st.title("🧠 The Focused Coach: Priority Assistant")
st.caption("Dibangun dengan Gemini API oleh [Nama Anda]")

# Inisialisasi Sesi Chat Gemini (Hanya dijalankan sekali)
if "chat_session" not in st.session_state:
    # Konfigurasi model dengan System Instruction
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION
    )
    st.session_state.chat_session = client.chats.create(
        model="gemini-2.5-flash",
        config=config
    )
    # Pesan pembuka
    st.session_state.messages = [
        {"role": "assistant", "content": "Halo! Saya The Focused Coach. Berikan daftar tugas Anda dan mari kita prioritaskan hari ini."}
    ]

# Tampilkan semua riwayat pesan
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Fungsi untuk mengirim pesan ke Gemini
def send_message(prompt):
    try:
        # Kirim prompt ke sesi chat yang sudah ada (dengan memory)
        response = st.session_state.chat_session.send_message(prompt)
        
        # Simpan pesan pengguna dan respons bot ke state
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.messages.append({"role": "assistant", "content": response.text})
    except Exception as e:
        # Tampilkan pesan error jika API gagal
        st.error(f"Terjadi kesalahan pada Gemini API: {e}")

# Input chat pengguna (dijalankan berulang kali)
if prompt := st.chat_input("Masukkan tugas baru atau tanyakan tentang prioritas..."):
    with st.spinner("Coach sedang menganalisis dan memprioritaskan..."):
        send_message(prompt)
        st.rerun() # Refresh aplikasi untuk menampilkan respons baru

# --- Fitur Kreatif di Sidebar ---
st.sidebar.header("Fitur Tambahan: Draft Email")
task_to_draft = st.sidebar.text_input(
    "Deskripsikan tugas yang ingin dibuatkan draft email:", 
    key="draft_task"
)

def generate_draft(task_description):
    """Mengirim prompt spesifik untuk membuat draft email."""
    prompt = f"""
    Buatlah draft email singkat dan profesional (maksimal 4 baris isi) 
    untuk memulai tugas ini: '{task_description}'. Fokus pada tujuan tugas 
    dan langkah pertama. Gunakan salam pembuka dan penutup yang umum.
    """
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash", # Boleh menggunakan model yang sama atau yang lain
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Gagal membuat draft: {e}"

if st.sidebar.button("🚀 Buat Draft Email"):
    if task_to_draft:
        with st.sidebar.spinner("Menghasilkan Draft Email..."):
            draft_output = generate_draft(task_to_draft)
            st.sidebar.markdown("---")
            st.sidebar.subheader("📝 Hasil Draft:")
            st.sidebar.code(draft_output, language="text")
    else:
        st.sidebar.warning("Mohon masukkan deskripsi tugas.")