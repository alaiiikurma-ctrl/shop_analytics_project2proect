import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import matplotlib.pyplot as plt

engine = create_engine("postgresql+psycopg2://postgres:1234@localhost/ticketdatabase")


df = pd.read_sql("SELECT * FROM tickets", engine)

df['created_at'] = pd.to_datetime(df['created_at'])
df['closed_at'] = pd.to_datetime(df['closed_at'])

df['closed_at'] = df['closed_at'].fillna(pd.Timestamp.now())

df = df.drop_duplicates()


daily_tickets = (
    df.groupby(df['created_at'].dt.date)
    .size()
    .reset_index(name='ticket_count')
)

daily_tickets['rolling_mean'] = (
    daily_tickets['ticket_count']
    .rolling(window=7)
    .mean()
)



df['month'] = df['created_at'].dt.to_period('M')

pivot = pd.pivot_table(
    df,
    index='month',
    columns='status',
    values='ticket_id',
    aggfunc='count',
    fill_value=0
)



monthly = (
    df.groupby(df['created_at'].dt.to_period('M'))
    .size()
)

monthly = monthly.to_frame('tickets')

monthly['pct_change'] = (
    monthly['tickets']
    .pct_change() * 100
)



monthly_counts = (
    df.groupby(df['created_at'].dt.to_period('M'))
    .size()
)

plt.figure(figsize=(10,5))
monthly_counts.plot(kind='line', marker='o')

plt.title('Айлар бойынша өтінімдер саны')
plt.xlabel('Ай')
plt.ylabel('Өтінім саны')
plt.grid(True)

plt.show()



top_categories = (
    df['category_id']
    .value_counts()
    .head(5)
)

plt.figure(figsize=(8,5))
top_categories.plot(kind='bar')

plt.title('ТОП-5 категория')
plt.xlabel('Категория ID')
plt.ylabel('Өтінім саны')

plt.show()



status_counts = df['status'].value_counts()

plt.figure(figsize=(7,7))

plt.pie(
    status_counts,
    labels=status_counts.index,
    autopct='%1.1f%%'
)

plt.title('Өтінім мәртебелерінің үлесі')

plt.show()



closed_df = df[df['status'] == 'Closed'].copy()

closed_df['close_hours'] = (
    closed_df['closed_at'] -
    closed_df['created_at']
).dt.total_seconds() / 3600

plt.figure(figsize=(8,5))

plt.scatter(
    closed_df['ticket_id'],
    closed_df['close_hours']
)

plt.title('Өтінім және жабылу уақыты')
plt.xlabel('Ticket ID')
plt.ylabel('Жабылу уақыты (сағат)')

plt.show()




plt.figure(figsize=(8,5))

plt.hist(
    closed_df['close_hours'],
    bins=20
)

plt.title('Жабылу уақытының таралуы')
plt.xlabel('Сағат')
plt.ylabel('Жиілік')

plt.show()