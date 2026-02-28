import streamlit as st
import pandas as pd

# Set page configuration
st.set_page_config(page_title="Data Cleaning App", layout="wide")
st.title("🧹 Data Cleaning App")

# --- a.) User can upload CSV or Excel ---
st.subheader("1. Upload Dataset")
uploaded_file = st.file_uploader("Upload your CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is not None:
    # Use session_state to store the dataframe so it doesn't reset on every button click
    if 'df' not in st.session_state or st.session_state.get('file_name') != uploaded_file.name:
        st.session_state.file_name = uploaded_file.name
        
        # Read the file based on its extension
        try:
            if uploaded_file.name.endswith('.csv'):
                st.session_state.df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith('.xlsx'):
                st.session_state.df = pd.read_excel(uploaded_file)
        except Exception as e:
            st.error(f"Error loading file: {e}")
            st.stop()

    # Assign session state dataframe to a local variable for easier access
    df = st.session_state.df

    # Show a preview of the uploaded data
    st.write("**Data Preview:**")
    st.dataframe(df.head())


    # --- b.) Show missing values and duplicate records ---
    st.subheader("2. Data Quality Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("Missing Values Summary")
        missing_data = df.isnull().sum()
        # Filter to show only columns with missing values to keep it clean
        missing_data = missing_data[missing_data > 0] 
        if not missing_data.empty:
            st.write(missing_data)
        else:
            st.write("No missing values found!")

    with col2:
        st.info("Duplicate Records Summary")
        duplicate_count = df.duplicated().sum()
        st.write(f"Total duplicate rows: **{duplicate_count}**")


    # --- Operations Section ---
    st.subheader("3. Data Cleaning Operations")
    col_a, col_b, col_c = st.columns(3)

    # --- c.) Button for removing missing values ---
    with col_a:
        if st.button("Drop Missing Values"):
            if df.isnull().sum().sum() > 0:
                st.session_state.df = df.dropna()
                st.success("Successfully dropped all rows with missing values!")
                st.rerun() # Refresh the app to show updated data
            else:
                st.warning("No missing values to drop.")

    # --- d.) Button for handling (filling) missing values ---
    with col_b:
        if st.button("Fill Missing Values"):
             if df.isnull().sum().sum() > 0:
                 # Auto-fill logic: Mean for numeric columns, Mode for categorical columns
                 for col in df.columns:
                     if df[col].isnull().sum() > 0:
                         if pd.api.types.is_numeric_dtype(df[col]):
                             df[col] = df[col].fillna(df[col].mean())
                         else:
                             df[col] = df[col].fillna(df[col].mode()[0])
                 st.session_state.df = df
                 st.success("Missing values filled (Numeric with Mean, Text with Mode)!")
                 st.rerun()
             else:
                 st.warning("No missing values to fill.")

    # --- e.) Button for removing duplicate values ---
    with col_c:
        if st.button("Remove Duplicates"):
            if duplicate_count > 0:
                st.session_state.df = df.drop_duplicates()
                st.success("Successfully removed duplicate rows!")
                st.rerun()
            else:
                st.warning("No duplicates found.")


    # --- f.) Provide a clean file to the user ---
    st.subheader("4. Download Cleaned Data")
    
    # Convert dataframe to CSV for downloading
    @st.cache_data
    def convert_df(dataframe):
        return dataframe.to_csv(index=False).encode('utf-8')

    csv_data = convert_df(st.session_state.df)

    st.download_button(
        label="Download Cleaned File as CSV",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv",
    )