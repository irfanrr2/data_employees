import mysql.connector 
import pandas as pd
from datetime import datetime as dt
import matplotlib.pyplot as plt
import seaborn as sns
import re 

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Admin123",
        database="company"
    )

def get_data():
    try:
        conn = get_connection()
        mycursor = conn.cursor()
        query = """
        SELECT 
            id,
            CONCAT(first_name, ' ', last_name) AS full_name,
            date_of_birth,
            TIMESTAMPDIFF(YEAR, date_of_birth, CURDATE()) AS age,
            CASE religion
                WHEN 1 THEN 'Islam'
                WHEN 2 THEN 'Kristen'
                WHEN 3 THEN 'Katolik'
                WHEN 4 THEN 'Hindu'
                WHEN 5 THEN 'Buddha'
                WHEN 6 THEN 'Konghucu'
                ELSE 'Unknown'
            END AS religion,
            CASE gender
                WHEN 'M' THEN 'Male'
                WHEN 'F' THEN 'Female'
                ELSE 'Unknown'
            END AS gender,
            address_city, 
            email,
            phone_number, 
            CASE education
                WHEN 1 THEN 'SMA'
                WHEN 2 THEN 'D3'
                WHEN 3 THEN 'S1'
                WHEN 4 THEN 'S2'
                WHEN 5 THEN 'S3'
                ELSE 'Unknown'
            END AS education,
            join_date,
            TIMESTAMPDIFF(YEAR, join_date, CURDATE()) AS service_years,
            title,
            division,
            salary,
            CASE grade
                WHEN 'A' THEN 'Junior'
                WHEN 'B' THEN 'Senior'
                WHEN 'C' THEN 'Supervisor'
                WHEN 'D' THEN 'Manager'
                WHEN 'E' THEN 'VP'
                WHEN 'F' THEN 'Director'
                ELSE 'Unknown'
            END AS grade,
            CASE marital_status
                WHEN 1 THEN 'Single'
                WHEN 2 THEN 'Married'
                WHEN 3 THEN 'Widow'
                ELSE 'Unknown'
            END AS marital_status
        FROM data_employees7;
        """
        mycursor.execute(query)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns=mycursor.column_names)
        return df
    except Exception as e:
        print(f"Gagal ambil data: {e}")
        return pd.DataFrame()
    finally:
        try:
            mycursor.close(); conn.close()
        except: pass

# SHOW DATA
def show_data():
    df = get_data()
    if not df.empty:
        print(df)
    else:
        print("Tidak ada data atau gagal mengambil data.")


# _ADD DATA_

# dictionary
RELIGION_MAP = {'Islam':1, 'Kristen':2, 'Katolik':3, 'Hindu':4, 'Buddha':5, 'Konghucu':6}
GENDER_MAP = {'Male': 'M', 'Female': 'F'}
EDUCATION_MAP = {'Sma':1, 'D3':2, 'S1':3, 'S2':4, 'S3':5}
GRADE_MAP = {'Junior':'A','Senior':'B','Supervisor':'C','Manager':'D','VP':'E','Director':'F'}
MARITAL_MAP = {'Single':1,'Married':2,'Widow':3}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$") #abjadapapun kecuali @ dan space, @, . .
PHONE_RE = re.compile(r"^(?:\+62|62|0)(?:\s?\d){8,13}$") #nomor diawali salah satu +62|62|0, boleh ada space 1x, '-' gabisa, 8-13 digit.

# validate function
def input_with_validation(prompt, valid_map, default_value=None):
    while True:
        user_input = input(prompt).strip().title()
        if user_input in valid_map:
            return valid_map[user_input]
        elif default_value is not None and user_input == "":
            return default_value
        else:
            print(f"Pilihan tidak valid. Pilih dari: {', '.join(valid_map.keys())}")

def input_date(prompt):
    while True:
        date_str = input(prompt).strip()
        try:
            dt.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Format tanggal tidak valid. Gunakan YYYY-MM-DD.")

def input_integer(prompt):
    while True:
        value = input(prompt).strip()
        if value.isdigit():
            return int(value)
        print("Harus berupa angka saja.")

def input_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input tidak boleh kosong.")

def input_email(prompt="Email: "):
    while True:
        v = input(prompt).strip().lower()
        if EMAIL_RE.match(v): return v
        print("Format email tidak valid.")

def input_phone(prompt="Phone: "):
    while True:
        v = input(prompt).strip()
        if PHONE_RE.match(v): return v
        print("Format No HP tidak valid.")
# TAMBAH DATA
def tambah_data():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
        INSERT INTO data_employees7 
        (first_name, last_name, date_of_birth, religion, gender, address_city, email, phone_number, education, join_date, title, division, salary, grade, marital_status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) 
        """ #15 values

        data = {
            "first_name": input_non_empty("First name: ").title(), #title
            "last_name": input_non_empty("Last name: ").title(),
            "date_of_birth": input_date("Date of birth (YYYY-MM-DD): "), #datetime
            "religion": input_with_validation("Religion (Islam/Kristen/Katolik/Hindu/Buddha/Konghucu): ", RELIGION_MAP, 1), #dictionary
            "gender": input_with_validation("Gender (Male/Female): ", GENDER_MAP, 'M'),
            "address_city": input_non_empty("City: ").title(),
            "email": input_email("Email: ").lower(), #regex
            "phone_number": input_phone("Phone (Diawali +62): "), #regex
            "education": input_with_validation("Education (SMA/D3/S1/S2/S3): ", EDUCATION_MAP, 3),
            "join_date": input_date("Join date (YYYY-MM-DD): "),
            "title": input_non_empty("Position: ").title(), 
            "division": input_non_empty("Division (IT/HRD/Finance/Marketing/Sales): ").title(),
            "salary": input_integer("Salary: "),
            "grade": input_with_validation("Grade (Junior/Senior/Supervisor/Manager/VP/Director): ", GRADE_MAP, 'A'),
            "marital_status": input_with_validation("Marital status (Single/Married/Widow): ", MARITAL_MAP, 1)
        }

        val = tuple(data.values())
        cursor.execute(sql, val)
        conn.commit()
        print("\nData berhasil ditambahkan!")

    except Exception as e:
        print("Gagal menambahkan data:", e)
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


# DELETE DATA
def delete_data():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        del_id = input("Masukkan ID yang ingin dihapus: ").strip()
        if not del_id:
            print("ID tidak boleh kosong.")
            return

        # Cek data 
        cursor.execute("SELECT first_name, last_name, date_of_birth FROM data_employees7 WHERE id = %s", (del_id,))
        data = cursor.fetchone()

        # confirm data
        if data:
            print("\nData yang akan dihapus:")
            print("Nama          :", data[0] + " " + data[1])
            print("Tanggal Lahir :", data[2])

            confirm = input("Yakin ingin hapus? (Y/N): ").strip().upper()
            if confirm == "Y":
                cursor.execute("DELETE FROM data_employees7 WHERE id = %s", (del_id,))
                conn.commit()
                print("\nData berhasil dihapus!")
            else:
                print("\nPenghapusan dibatalkan.")
        else:
            print("\nID tidak ditemukan!")

    except Exception as e:
        print("\nTerjadi kesalahan saat menghapus data:", e)

    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# AVERAGE SALARY
def average_salary():
    df = get_data()

    result = df.groupby('grade')['salary'].mean().round(0).astype(int).reset_index().sort_values(by='salary', ascending=False)

    print("\nRata-rata gaji per level:")
    print(result.to_string(index=False))

# AVERAGE AGE
def average_age():
    df = get_data()

    avg_per_grade = df.groupby("grade")["age"].mean().round(2).reset_index()
    #total_karyawan = len(df)#
    print("\nRata-rata umur karyawan per grade:")
    print(avg_per_grade.to_string(index=False))
    print("\nRata-rata umur seluruh karyawan:", round(df["age"].mean(), 2))

# MIN MAX AGE
def min_max_age():
    df = get_data()
    if df.empty:
        print("Data kosong."); return
    
    termuda = df.loc[df['age'].idxmin()]
    tertua = df.loc[df['age'].idxmax()]
    print(f"\nUmur termuda karyawan: {termuda['full_name']} ({termuda['age']} tahun)")
    print(f"Umur tertua karyawan: {tertua['full_name']} ({tertua['age']} tahun)")

# MIN MAX SALARY
def min_max_salary():
    df = get_data()
    if df.empty:
        print("Data kosong."); return
    min_salary = df.loc[df["salary"].idxmin()]
    max_salary = df.loc[df["salary"].idxmax()]

    print("\nKaryawan dengan gaji TERKECIL:")
    print(f"Nama          : {min_salary['full_name']}")
    print(f"Gaji          : {min_salary['salary']:,}")
    print(f"Posisi        : {min_salary['title']}")

    print("\nKaryawan dengan gaji TERBESAR:")
    print(f"Nama          : {max_salary['full_name']}")
    print(f"Gaji          : {max_salary['salary']:,}")
    print(f"Posisi        : {max_salary['title']}")


# PENSIUN
def calon_pensiun():
    df = get_data()
    
    pensiun_df = df[df["age"] >= 58][["id", "full_name", "age","service_years","salary"]]

    if pensiun_df.empty:
        print("\nTidak ada karyawan yang mendekati pensiun (60 tahun).")
    else:
        print("\nCalon pensiun (Mendekati 60 tahun):")
        print(pensiun_df.to_string(index=False))

# ULANG TAHUN
def ulang_tahun():
    df = get_data()
    df["date_of_birth"] = pd.to_datetime(df["date_of_birth"])

    while True:
        print("\nMenu Ulang Tahun")
        print("1. Lihat ulang tahun bulan ini")
        print("2. Pilih bulan (1-12)")
        print("0. Kembali")

        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            bulan_ini = dt.now().month
            ultah_df = df[df["date_of_birth"].dt.month == bulan_ini][["full_name", "date_of_birth"]]
            ultah_df = ultah_df.rename(columns={"full_name": "Nama", "date_of_birth": "Tanggal Lahir"})

            if ultah_df.empty:
                print("\nTidak ada karyawan yang berulang tahun bulan ini.")
            else:
                print("\nDaftar ulang tahun bulan ini:")
                print(ultah_df.to_string(index=False))

        elif pilih == "2":
            bulan = int(input("Masukkan angka bulan (1-12): ").strip())
            ultah_df = df[df["date_of_birth"].dt.month == bulan][["full_name", "date_of_birth"]]
            ultah_df = ultah_df.rename(columns={"full_name": "Nama", "date_of_birth": "Tanggal Lahir"})

            if ultah_df.empty:
                print(f"\nTidak ada karyawan yang berulang tahun di bulan {bulan}.")
            else:
                print(f"\nDaftar ulang tahun bulan {bulan}:")
                print(ultah_df.to_string(index=False))

        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid, coba lagi.")

# VISUALIZATION

# DISTRIBUSI KARYAWAN
def plot_grade_distribution():
    df = get_data()
    order = df['grade'].value_counts().sort_values(ascending=False).index
    
    sns.countplot(x='grade', data=df, order=order, palette='bright')
    plt.title("Distribusi Karyawan per Grade", fontsize=16, fontweight='bold')
    plt.xlabel("Grade", fontsize=12, fontweight='bold')
    plt.ylabel("Jumlah Karyawan", fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.show()

# DISTRIBUSI GENDER 
def plot_gender_distribution():
    df = get_data()
    total = len(df)
    gender_count = df['gender'].value_counts()
    plt.pie(gender_count, labels=gender_count.index, autopct='%1.1f%%', startangle=90)
    plt.title("Distribusi Gender Karyawan", fontsize=16, fontweight='bold')
    plt.figtext(0.5, 0.02, f"Total Karyawan: {total}", ha="center", fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.show()

# DISTRIBUSI RELIGION
def plot_religion_distribution():
    df = get_data()
    total = len(df)
    religion_count = df['religion'].value_counts()
    plt.pie(religion_count, labels=religion_count.index, autopct='%1.1f%%', startangle=90)
    plt.title("Distribusi Agama Karyawan", fontsize=16, fontweight='bold')
    plt.figtext(0.5, 0.02, f"Total Karyawan: {total}", ha="center", fontsize=12, fontweight='bold')
    plt.show()

# DISTRIBUSI EDUCATION
def plot_education_distribution():
    df = get_data()
    order = df['education'].value_counts().index
    sns.countplot(x='education', data=df, order=order, palette='bright')
    plt.title("Distribusi Pendidikan Karyawan", fontsize=16, fontweight='bold')
    plt.xlabel("Pendidikan", fontsize=12, fontweight='bold')
    plt.ylabel("Jumlah Karyawan", fontsize=12, fontweight='bold')
    plt.show()


# --- EDIT DATA MENU ---
def data_edit():
    while True:
            print("\n--- EDIT DATA MENU ---")
            print("1. Tambah Karyawan")
            print("2. Hapus Karyawan")
            print("0. Kembali")
            sub_choice = input("Pilih: ")
            if sub_choice == "1":
                tambah_data()
            elif sub_choice == "2":
                delete_data()
            elif sub_choice == "0":
                break
            else:
                print("Pilihan tidak valid!")

# --- MENU STATISTICS ---
def data_statistics():
    while True:
        print("\n--- STATISTICS MENU ---")
        print("1. Rata-rata gaji per grade")
        print("2. Rata-rata umur karyawan")
        print("3. Umur Termuda dan Tertua")
        print("4. Gaji Terkecil dan Terbesar")
        print("5. Cek Pensiun")
        print("6. Cek Ulang Tahun") 
        print("0. Kembali")
        sub_choice = input("Pilih menu: ")
        if sub_choice == "1":
            average_salary()
        elif sub_choice == "2":
            average_age()
        elif sub_choice == "3":
            min_max_age()
        elif sub_choice == "4":
            min_max_salary()
        elif sub_choice == "5":
            calon_pensiun()
        elif sub_choice == "6":
            ulang_tahun()
        elif sub_choice == "0":
            break
        else:
            print("Pilihan tidak valid!")


# --- MENU DATA VISUALISASI ---
def data_visualization():
    while True:
        print("\n--- VISUALISASI DATA MENU ---")
        print("1. Distribusi Karyawan per Grade")
        print("2. Distribusi Gender Karyawan")
        print("3. Distribusi Agama Karyawan")
        print("4. Distribusi Pendidikan Karyawan")
        print("0. Kembali")
        sub_choice = input("Pilih sub-menu: ").strip()
        if sub_choice == "1":
            plot_grade_distribution()
        elif sub_choice == "2":
            plot_gender_distribution()
        elif sub_choice == "3":
            plot_religion_distribution()
        elif sub_choice == "4":
            plot_education_distribution()
        elif sub_choice == "0":
            break
        else:
            print("Pilihan tidak valid!")

# === MENU UTAMA ===
while True:
    print("\n=== MENU UTAMA ===")
    print("1. Show Data")
    print("2. Edit Data")
    print("3. Statistics")
    print("4. Visualisasi")
    print("5. Keluar")
    choice = input("Pilih menu: ")
    if choice == "1":
        show_data()
    elif choice == "2":
        data_edit()
    elif choice == "3":
        data_statistics()
    elif choice == "4":
        data_visualization()
    elif choice == "5":
        print("Keluar Aplikasi ...")
        break
    else:
        print("Pilihan tidak valid!")