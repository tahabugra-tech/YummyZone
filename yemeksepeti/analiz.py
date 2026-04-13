import streamlit as st
from sqlalchemy import create_engine
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from datetime import date, timedelta

st.set_page_config(page_title="Restoran Analiz Paneli", layout="wide")

DATABASE_FILE_NAME = 'db.sqlite3'

# ---  Veritabanı bağlantısı ---
if "db_connected" not in st.session_state:
    try:
        engine = create_engine(f'sqlite:///{DATABASE_FILE_NAME}')
        st.session_state["engine"] = engine
        st.session_state["db_connected"] = True
        st.sidebar.success(" Veritabanına bağlanıldı.")
    except Exception as e:
        st.sidebar.error(f" Veritabanı hatası: {e}")
        st.stop()
else:
    engine = st.session_state["engine"]

# ---  SQL'den veri çekme ---
def getDataFromSql(query):
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

# ---  Sorgular ---

def allRestaurantsWithOrders(start_date, end_date, top_n=5, order="DESC"):
    sql = f"""
        SELECT R.restaurant_name,
               COUNT(DISTINCT O.id) AS total_orders
        FROM order_restaurant R
        LEFT JOIN order_restaurantmenu MI ON MI.restaurant_id = R.id
        LEFT JOIN order_orderitem OI ON OI.meal_id = MI.id
        LEFT JOIN order_order O ON O.id = OI.order_id
            AND O.created_at BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY R.restaurant_name
        ORDER BY total_orders {order}
        LIMIT {top_n};
    """
    return getDataFromSql(sql)

def allMealsWithOrders(start_date, end_date, top_n=5, order="DESC"):
    sql = f"""
        SELECT MI.food_name,
               R.restaurant_name,
               COALESCE(SUM(OI.quantity), 0) AS total_quantity
        FROM order_restaurantmenu MI
        JOIN order_restaurant R ON MI.restaurant_id = R.id
        LEFT JOIN order_orderitem OI ON OI.meal_id = MI.id
        LEFT JOIN order_order O ON O.id = OI.order_id
            AND O.created_at BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY MI.food_name, R.restaurant_name
        ORDER BY total_quantity {order}
        LIMIT {top_n};
    """
    return getDataFromSql(sql)

# ---  Sol Menü ---
st.sidebar.title(" Menü")
page = st.sidebar.radio(
    "Bir analiz seç:",
    [
        "",
        " En Çok Sipariş Alan Restoranlar",
        " En Az Sipariş Alan Restoranlar",
        " En Çok Sipariş Edilen Ürünler",
        " En Az Sipariş Edilen Ürünler"
    ],
    index=0
)

# ---  Tarih Aralığı ---
st.sidebar.markdown("---")
start_date = st.sidebar.date_input("Başlangıç", date.today() - timedelta(days=30))
end_date = st.sidebar.date_input("Bitiş", date.today())

if start_date > end_date:
    st.error("Başlangıç tarihi bitişten büyük olamaz.")
    st.stop()

# ---  İçerik ---
if page == "":
    st.write("Sol menüden bir analiz seç.")

elif page == " En Çok Sipariş Alan Restoranlar":
    st.header(" En Çok Sipariş Alan 5 Restoran")
    df = allRestaurantsWithOrders(start_date, end_date, order="DESC")
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(df["restaurant_name"], df["total_orders"], color="#4CAF50")
        ax.set_xlabel("Toplam Sipariş")
        ax.set_xlim(left=0)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.invert_yaxis()
        st.pyplot(fig)

elif page == " En Az Sipariş Alan Restoranlar":
    st.header(" En Az Sipariş Alan 5 Restoran")
    df = allRestaurantsWithOrders(start_date, end_date, order="ASC")
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(df["restaurant_name"], df["total_orders"], color="#F44336")
        ax.set_xlabel("Toplam Sipariş")
        ax.set_xlim(left=0)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.invert_yaxis()
        st.pyplot(fig)

elif page == " En Çok Sipariş Edilen Ürünler":
    st.header(" En Çok Sipariş Edilen 5 Ürün")
    df = allMealsWithOrders(start_date, end_date, order="DESC")
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(df["food_name"], df["total_quantity"], color="#2196F3")
        ax.set_xlabel("Toplam Sipariş Adedi")
        ax.set_xlim(left=0)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.invert_yaxis()
        st.pyplot(fig)

elif page == " En Az Sipariş Edilen Ürünler":
    st.header(" En Az Sipariş Edilen 5 Ürün")
    df = allMealsWithOrders(start_date, end_date, order="ASC")
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(df["food_name"], df["total_quantity"], color="#9E9E9E")
        ax.set_xlabel("Toplam Sipariş Adedi")
        ax.set_xlim(left=0)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.invert_yaxis()
        st.pyplot(fig)

st.markdown("---")
st.caption("YummyZone Analiz")


