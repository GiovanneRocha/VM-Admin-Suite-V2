import pandas as pd

def build_cashflow(ap: list[dict], ar: list[dict], group: str = 'day', include_po: bool = False, po: list[dict] | None = None):
    df_ap = pd.DataFrame(ap)
    df_ar = pd.DataFrame(ar)
    frames = []
    if not df_ap.empty:
        df_ap['due_date'] = pd.to_datetime(df_ap['due_date'])
        df_ap['amount'] = -df_ap['amount'].astype(float)
        frames.append(df_ap[['due_date','amount']])
    if not df_ar.empty:
        df_ar['due_date'] = pd.to_datetime(df_ar['due_date'])
        df_ar['amount'] = df_ar['amount'].astype(float)
        frames.append(df_ar[['due_date','amount']])
    if include_po and po is not None:
        df_po = pd.DataFrame(po)
        if not df_po.empty:
            df_po['due_date'] = pd.to_datetime(df_po.get('due_date', df_po.get('issue_date')))
            df_po['amount'] = -df_po['amount'].astype(float)
            frames.append(df_po[['due_date','amount']])

    if not frames:
        return pd.DataFrame(columns=['date','inflow','outflow','net','cumulative'])

    df = pd.concat(frames, ignore_index=True)

    if group == 'week':
        grp = df.groupby(df['due_date'].dt.to_period('W').apply(lambda r: r.start_time.date()))['amount'].sum().reset_index()
    elif group == 'month':
        grp = df.groupby(df['due_date'].dt.to_period('M').apply(lambda r: r.start_time.date()))['amount'].sum().reset_index()
    else:
        grp = df.groupby(df['due_date'].dt.date)['amount'].sum().reset_index()

    grp.rename(columns={'due_date':'date', 'amount':'net'}, inplace=True)
    grp['inflow'] = grp['net'].apply(lambda x: x if x>0 else 0)
    grp['outflow'] = grp['net'].apply(lambda x: -x if x<0 else 0)
    grp['cumulative'] = grp['net'].cumsum()
    cols = ['date','inflow','outflow','net','cumulative']
    return grp[cols].sort_values('date')
