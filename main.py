### Dataset Input and Preprocessing ###
### 数据集输入和预处理 ###
# Imports and CSV loading
import csv
import sqlite3
import pandas as pd
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

file_name = "data/commute.csv"

commutes = []

# Read CSV
with open(file_name, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        row["delay_minutes"] = int(row["delay_minutes"])
        row["travel_time"] = int(row["travel_time"])

        commutes.append(row)

# SQLite database connection and create db file
conn = sqlite3.connect("data/commute.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS commutes (
    date TEXT,
    scheduled_time TEXT,
    actual_time TEXT,
    delay_minutes INTEGER,
    weather TEXT,
    got_seat TEXT,
    travel_time INTEGER,
    arrival_time TEXT
)
""")

# Clear old records
cursor.execute("DELETE FROM commutes")

# Insert CSV into database
for commute in commutes:
    cursor.execute("""
    INSERT INTO commutes (
        date,
        scheduled_time,
        actual_time,
        delay_minutes,
        weather,
        got_seat,
        travel_time,
        arrival_time
    )

    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        commute["date"],
        commute["scheduled_time"],
        commute["actual_time"],
        commute["delay_minutes"],
        commute["weather"],
        commute["got_seat"],
        commute["travel_time"],
        commute["arrival_time"]
    ))

# Save change
conn.commit()


### Database query functions ###
# SQL functions for GUI statistics, records and charts
### 数据查询调度函数列表 ###

# Get all commute records
# Use in commute records page to display all database records
# 调用位置在Commute Records页面用于显示数据库中的全部通勤记录
def get_all_records():
    cursor.execute("""
    SELECT * FROM commutes
    ORDER BY date
    """)
    return cursor.fetchall()


# Get total number of journeys
# use in overview page to display the total number of journeys
# 调用位置在Overview页面用于显示通勤总次数
def get_total_journeys():
    cursor.execute("SELECT COUNT(*) FROM commutes")
    return cursor.fetchone()[0]


# Get average delay
# Use in overview page to display the average delay
# 调用位置在Overview页面用于显示所有通勤记录的平均延误
def get_average_delay():
    cursor.execute("SELECT AVG(delay_minutes) FROM commutes")
    result = cursor.fetchone()[0]

    if result is None:
        return 0

    return round(result, 2)


# Get average delay by weather
# Use in weather analysis page and create_weather_chart()
# 调用位置在Weather Analysis页面及create_weather_chart()柱状图函数
def get_weather_delay():
    cursor.execute("""
    SELECT weather, COUNT(*), AVG(delay_minutes)
    FROM commutes
    GROUP BY weather
    ORDER BY AVG(delay_minutes) DESC
    """)
    return cursor.fetchall()


# Get records for a selected weather
# Use in filter_weather() to filter records by weather
# 调用位置在filter_weather()函数，用于筛选指定天气的通勤记录
def get_records_by_weather(weather):
    cursor.execute("""
    SELECT * FROM commutes
    WHERE weather = ?
    ORDER BY date
    """, (weather,))

    return cursor.fetchall()


# Get available months for longest delays
# Use in show_longest_delays() to display available months
# 调用位置在show_longest_delays()函数，用于生成可选择的月份列表
def get_delay_months():
    cursor.execute("""
    SELECT DISTINCT SUBSTR(date, 1, 7)
    FROM commutes
    ORDER BY SUBSTR(date, 1, 7)
    """)
    return [row[0] for row in cursor.fetchall()]


# Get the five longest delays for a selected month
# Use in show_month_delays() to display the top five delays
# 调用位置在show_month_delays()函数，用于显示所选月份延误最长的五条记录
def get_longest_delays(month):
    cursor.execute("""
    SELECT date, delay_minutes, weather, travel_time
    FROM commutes
    WHERE SUBSTR(date, 1, 7) = ?
    ORDER BY delay_minutes DESC
    LIMIT 5
    """, (month,))
    return cursor.fetchall()


# Get seat availability counts
# Use in show_month_delays() to display the top five delays
# 调用位置在show_month_delays()函数，用于显示所选月份延误最长的五条记录
def get_seat_counts():
    cursor.execute("""
    SELECT got_seat, COUNT(*)
    FROM commutes
    GROUP BY got_seat
    """)
    return cursor.fetchall()


###  add with more functions later from there ###
### 更多功能开发中... ###


### Pandas Analysis Functions ###
# Load SQLite data into a DataFrame
# Analyse the data for GUI statistics and charts
df = pd.read_sql("SELECT * FROM commutes", conn)

# Convert date to datetime
df["date"] = pd.to_datetime(df["date"])


# Get delay records by date
# Use in create_delay_chart() to create the delay by date chart
# 调用位置在create_delay_chart()函数，用于制作每日延误折线图
def get_delay_by_date():
    result = df.groupby("date")["delay_minutes"].mean()
    return result.sort_index()


# Get average travel time by weather
# Use in weather analysis page and create_travel_weather_chart()
# 调用位置在Weather Analysis页面及create_travel_weather_chart()柱状图函数
def get_travel_time_by_weather():
    result = df.groupby("weather")["travel_time"].mean()
    return result.sort_values(ascending=False)


# Get average travel time with and without a seat
# Use in show_seat_analysis() to display average travel time
# 调用位置在show_seat_analysis()函数，用于显示有无座位的平均行程时间
def get_travel_time_by_seat():
    result = df.groupby("got_seat")["travel_time"].mean()
    return result


# Get average delay by day of week
# Use in create_weekday_chart() to create the weekday delay chart
# 调用位置在create_weekday_chart()函数，用于制作每周不同日期的延误柱状图

def get_delay_by_weekday():
    data = df.copy()

    data["weekday"] = data["date"].dt.day_name()

    result = data.groupby("weekday")["delay_minutes"].mean()

    days = ["Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"]

    return result.reindex(days).dropna()


# Get relationship between delay and travel time
# Use in create_scatter_chart() to create the delay vs travel time chart
# 调用位置在create_scatter_chart()函数，用于制作延误与行程时间的散点图
def get_delay_travel_data():
    return df[["delay_minutes", "travel_time"]].copy()

### 准备图表数据，利用pandas分析 ###
### Prepare data for chart and analysis using pandas. ###


### Matplotlib chart functions for Tkinter to create graphs ###
# Figure import moved to the top
# from matplotlib.figure import Figure

### 函数调用matplotlib把数据制作成图标 ###
### Use the matplotlib function to create charts from data ###

# Delay by date - Line chart
# Use in show_delay_analysis() to display the delay by date chart
# 调用位置在show_delay_analysis()函数，用于显示每日延误折线图
def create_delay_chart():
    data = get_delay_by_date()

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.plot(data.index, data.values, marker="o")

    ax.set_title("DART Delay by Date")
    ax.set_xlabel("Date")
    ax.set_ylabel("Average Delay (minutes)")

    fig.autofmt_xdate()
    fig.tight_layout()

    return fig


# Average delay by weather - Bar chart
# Use in show_weather_graph() to display the weather delay chart
# 调用位置在show_weather_graph()函数，用于显示不同天气的平均延误柱状图
def create_weather_chart():
    data = get_weather_delay()

    weather = [row[0] for row in data]
    delays = [row[2] for row in data]

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.bar(weather, delays)

    ax.set_title("Average Delay by Weather")
    ax.set_xlabel("Weather")
    ax.set_ylabel("Average Delay (minutes)")

    fig.tight_layout()

    return fig


# Average travel time by weather - Bar chart
# Use in show_weather_analysis() to display travel time by weather
# 调用位置在show_weather_analysis()函数，用于显示不同天气的平均行程时间柱状图
def create_travel_weather_chart():
    data = get_travel_time_by_weather()

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.bar(data.index, data.values)

    ax.set_title("Average Travel Time by Weather")
    ax.set_xlabel("Weather")
    ax.set_ylabel("Average Travel Time (minutes)")

    fig.tight_layout()

    return fig


# Delay vs travel time - Scatter chart
# Use in show_delay_analysis() to display the scatter chart
# 调用位置在show_delay_analysis()函数，用于显示延误和行程时间的散点图
def create_scatter_chart():
    data = get_delay_travel_data()

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.scatter(data["delay_minutes"], data["travel_time"])

    ax.set_title("Delay vs Travel Time")
    ax.set_xlabel("Delay (minutes)")
    ax.set_ylabel("Travel Time (minutes)")

    fig.tight_layout()

    return fig


# Seat availability - Pie chart
# Use in show_seat_analysis() to display the seat availability chart
# 调用位置在show_seat_analysis()函数，用于显示有无座位的比例饼图
def create_seat_chart():
    data = get_seat_counts()

    labels = [row[0] for row in data]
    values = [row[1] for row in data]

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    if values:
        ax.pie(values, labels=labels, autopct="%1.1f%%")
    else:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")

    ax.set_title("Seat Availability")

    fig.tight_layout()

    return fig


# Average delay by weekday - Bar chart
# Use in show_delay_analysis() to display the weekday delay chart
# 调用位置在show_delay_analysis()函数，用于显示不同星期的平均延误柱状图
def create_weekday_chart():
    data = get_delay_by_weekday()

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.bar(data.index, data.values)

    ax.set_title("Average Delay by Weekday")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Average Delay (minutes)")

    ax.tick_params(axis="x", labelrotation=45)

    fig.tight_layout()

    return fig


### Tkinter GUI ###
# Create figures using SQL or pandas results

# Tkinter and matplotlib imports moved to the top
# import tkinter as tk
# from tkinter import ttk
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg



### Window and menu setup ###
### 创建主窗口及左侧菜单 ###
# Main window
root = tk.Tk()
root.title("DART Commute Analysis")
root.geometry("1100x700")
root.minsize(850, 550)

# Colours
bg_color = "#F5F7FA"
side_color = "#E8EDF3"
text_color = "#243447"

root.configure(bg=bg_color)

# Main layout
sidebar = tk.Frame(root, bg=side_color, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(root, bg=bg_color)
content.pack(side="right", fill="both", expand=True)

# Sidebar title
tk.Label(
    sidebar,
    text="DART Analysis",
    font=("Arial", 18, "bold"),
    bg=side_color,
    fg=text_color
).pack(pady=(30, 20))

# Menu choices
menu_items = [
    "Overview",
    "Commute Records",
    "Delay Analysis",
    "Weather Analysis",
    "Travel Time & Seats",
    "Longest Delays"
]

menu = tk.Listbox(
    sidebar,
    font=("Arial", 12),
    bg=side_color,
    fg=text_color,
    selectbackground="#397DB5",
    selectforeground="white",
    borderwidth=0,
    highlightthickness=0,
    activestyle="none",
    exportselection=False
)

menu.pack(fill="both", expand=True, padx=10)

for item in menu_items:
    menu.insert(tk.END, item)

# Quit button
# The function is defined later and called when clicked
quit_button = tk.Button(
    sidebar,
    text="Quit",
    font=("Arial", 12),
    command=lambda: close_app()
)
quit_button.pack(fill="x", padx=20, pady=20)



### GUI helper functions ###
### 用于清空页面、显示文字、图表及数据表格 ###
# Clear the content area
def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


# Add a page title
def add_title(title):
    tk.Label(
        content,
        text=title,
        font=("Arial", 21, "bold"),
        bg=bg_color,
        fg=text_color
    ).pack(anchor="w", padx=25, pady=(20, 15))


# Display text
def add_text(message):
    tk.Label(
        content,
        text=message,
        font=("Arial", 12),
        bg=bg_color,
        fg=text_color,
        justify="left"
    ).pack(anchor="w", padx=25, pady=5)


# Display a matplotlib figure
def show_figure(fig, parent=None):
    if parent is None:
        parent = content

    for widget in parent.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both", expand=True, padx=15, pady=10
    )


# Display database records as a table
def show_table(parent, columns, rows):
    table_frame = tk.Frame(parent)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    for col in columns:
        table.heading(col, text=col.replace("_", " ").title())
        table.column(col, width=120, anchor="center")

    for row in rows:
        table.insert("", "end", values=row)

    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=table.yview
    )
    table.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)



### GUI page functions, from all SQL, pandas, and matplotlib ###
### 用于显示不同页面及调用SQL、pandas和matplotlib函数 ###
# Overview page
def show_overview():
    clear_content()
    add_title("Overview")

    total = get_total_journeys()
    average = get_average_delay()

    add_text(f"Total Journeys: {total}")
    add_text(f"Average Delay: {average:.2f} minutes")

    add_text("Welcome to the DART Commute Analysis application.")
    add_text("Select a category from the left menu to explore the data.")


# Commute records page
def show_records():
    clear_content()
    add_title("Commute Records")

    rows = get_all_records()

    columns = [
        "date", "scheduled_time", "actual_time",
        "delay_minutes", "weather", "got_seat",
        "travel_time", "arrival_time"
    ]

    show_table(content, columns, rows)


# Delay analysis page
def show_delay_analysis():
    clear_content()
    add_title("Delay Analysis")

    buttons = tk.Frame(content, bg=bg_color)
    buttons.pack(fill="x", padx=25)

    chart_area = tk.Frame(content, bg=bg_color)
    chart_area.pack(fill="both", expand=True)

    tk.Button(
        buttons, text="Delay by Date",
        command=lambda: show_figure(create_delay_chart(), chart_area)
    ).pack(side="left", padx=5)

    tk.Button(
        buttons, text="Delay by Weekday",
        command=lambda: show_figure(create_weekday_chart(), chart_area)
    ).pack(side="left", padx=5)

    tk.Button(
        buttons, text="Delay vs Travel Time",
        command=lambda: show_figure(create_scatter_chart(), chart_area)
    ).pack(side="left", padx=5)

    show_figure(create_delay_chart(), chart_area)


# Weather analysis page
def show_weather_analysis():
    clear_content()
    add_title("Weather Analysis")

    results = get_weather_delay()

    for weather, count, average in results:
        add_text(
            f"{weather.title()}: {count} journeys, "
            f"average delay {average:.2f} minutes"
        )

    travel = get_travel_time_by_weather()
    for weather, average in travel.items():
        add_text(
            f"Average travel time ({weather}): {average:.1f} minutes"
        )

    # Weather filter
    filter_frame = tk.Frame(content, bg=bg_color)
    filter_frame.pack(fill="x", padx=25, pady=10)

    weather_choice = ttk.Combobox(
        filter_frame,
        values=[row[0] for row in results],
        state="readonly",
        width=15
    )
    weather_choice.pack(side="left", padx=5)

    # Display the chart or filtered records in the same area
    result_area = tk.Frame(content, bg=bg_color)
    result_area.pack(fill="both", expand=True)

    def show_weather_graph():
        show_figure(create_weather_chart(), result_area)

    def filter_weather():
        weather = weather_choice.get()

        if not weather:
            return

        for widget in result_area.winfo_children():
            widget.destroy()

        rows = get_records_by_weather(weather)

        columns = [
            "date", "scheduled_time", "actual_time",
            "delay_minutes", "weather", "got_seat",
            "travel_time", "arrival_time"
        ]

        show_table(result_area, columns, rows)

    tk.Button(
        filter_frame,
        text="Filter Records",
        command=filter_weather
    ).pack(side="left", padx=5)

    tk.Button(
        filter_frame,
        text="Back to Chart",
        command=show_weather_graph
    ).pack(side="left", padx=5)

    tk.Button(
        filter_frame,
        text="Travel Time by Weather",
        command=lambda: show_figure(create_travel_weather_chart(), result_area)
    ).pack(side="left", padx=5)

    show_weather_graph()


# Travel time and seats page
def show_seat_analysis():
    clear_content()
    add_title("Travel Time & Seats")

    seat_data = get_travel_time_by_seat()

    for seat, average in seat_data.items():
        add_text(
            f"Seat available ({seat}): "
            f"average travel time {average:.1f} minutes"
        )

    chart_area = tk.Frame(content, bg=bg_color)
    chart_area.pack(fill="both", expand=True)

    show_figure(create_seat_chart(), chart_area)


# Longest delays page
def show_longest_delays():
    clear_content()
    add_title("Longest Delays")

    months = get_delay_months()

    month_frame = tk.Frame(content, bg=bg_color)
    month_frame.pack(fill="x", padx=25, pady=10)

    tk.Label(
        month_frame, text="Select month:", bg=bg_color, fg=text_color
    ).pack(side="left", padx=5)

    month_choice = ttk.Combobox(
        month_frame, values=months, state="readonly", width=12
    )
    month_choice.pack(side="left", padx=5)

    result_area = tk.Frame(content, bg=bg_color)
    result_area.pack(fill="both", expand=True)

    def show_month_delays():
        month = month_choice.get()
        if not month:
            return

        for widget in result_area.winfo_children():
            widget.destroy()

        rows = get_longest_delays(month)
        columns = [
            "date", "delay_minutes", "weather", "travel_time"
        ]
        show_table(result_area, columns, rows)

    tk.Button(
        month_frame, text="Show Top 5", command=show_month_delays
    ).pack(side="left", padx=5)

    if months:
        month_choice.set(months[-1])
        show_month_delays()



### Menu controls ###
### 用于鼠标选择菜单及切换不同页面 ###
# Page selection
pages = [
    show_overview,
    show_records,
    show_delay_analysis,
    show_weather_analysis,
    show_seat_analysis,
    show_longest_delays
]


def open_selected_page():
    selected = menu.curselection()

    if selected:
        pages[selected[0]]()


def menu_selected(event):
    open_selected_page()


# Mouse-only menu selection
menu.bind("<<ListboxSelect>>", menu_selected)
menu.bind("<Key>", lambda event: "break")



### Application startup and exit ###
### 用于关闭数据库、退出程序及启动GUI ###
# Close the application
def close_app():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

# Open the first page
menu.selection_set(0)
menu.activate(0)
show_overview()

# Start the GUI
root.mainloop()