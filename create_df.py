import requests
import pandas as pd
import numpy as np

running_weeks = list(range(1,40))

# Define the API endpoint and parameters
url = "https://www.dunkest.com/api/stats/table"

params = {
    'season_id': 23,
    'mode': 'dunkest',
    'stats_type': 'avg',
    'weeks[]': running_weeks,
    'rounds[]': [1, 2, 3],
    'teams[]': [32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 56, 60, 75],
    'positions[]': [1, 2, 3],
    'player_search': '',
    'min_cr': 4,
    'max_cr': 35,
    'sort_by': 'pdk',
    'sort_order': 'desc',
    'iframe': 'yes'
}

# Make the GET request
response = requests.get(url, params=params)

# Check if request was successful
if response.status_code == 200:
    data = response.json()
    
    # Convert to DataFrame
    # The exact structure depends on the API response
    # Common patterns:
    
    # If data is directly a list of records:
    df = pd.DataFrame(data)
    
    # If data is nested under a key (e.g., 'players', 'results', 'data'):
    # df = pd.DataFrame(data['players'])  # adjust key name as needed
    
    # print(f"Data loaded successfully! Shape: {df.shape}")
    # print("\nFirst few rows:")
    # print(df.head())
    # print("\nColumn names:")
    # print(df.columns.tolist())
else:
    print(f"Error: {response.status_code}")
    print(response.text)

# Display the DataFrame


def weekly_stats(week):
    url = "https://www.dunkest.com/api/stats/table"

    # Define the query parameters as a dictionary
    params = {
    'season_id': 23,
    'mode': 'dunkest',
    'stats_type': 'avg',
    'weeks[]': week,
    'rounds[]': [1, 2, 3],
    'teams[]': [32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 56, 60, 75],
    'positions[]': [1, 2, 3],
    'player_search': '',
    'min_cr': 4,
    'max_cr': 35,
    'sort_by': 'pdk',
    'sort_order': 'desc',
    'iframe': 'yes'
    }
    
    # Define the headers for the request
    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "el-GR,el;q=0.9,en;q=0.8,es;q=0.7,de;q=0.6,it;q=0.5",
        "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
        "x-requested-with": "XMLHttpRequest"
    }
    
    # Make the GET request
    response = requests.get(url, params=params, headers=headers)
    
    # Check the response status
    if response.status_code == 200:
        # print("Request was successful!")
        data = response.json()  # Parse the JSON response
        # print(data)  # Print or handle the data as needed
    else:
        print(f"Request failed with status code {response.status_code}")

    df=pd.DataFrame(data)

    return df


weekly_df = pd.DataFrame()

# add the weeks here
weeks = running_weeks
# weeks = [8,9,10,11,12,13,14,15,16,17,18]
for w in weeks:
    tmp = weekly_stats(w)
    tmp['week'] = w
    weekly_df = pd.concat([weekly_df,tmp])

weekly_df['pdk'] = weekly_df['pdk'].astype(float)
weekly_df['cr'] = weekly_df['cr'].astype(float)
weekly_df['plus'] = weekly_df['plus'].astype(float)
weekly_df['is_plus'] = weekly_df['plus']>0
weekly_df['is_plus'] = weekly_df['is_plus'].astype(int)

weekly_df['is_below_minus_3'] = weekly_df['plus']<=(-0.3)
weekly_df['is_below_minus_3'] = weekly_df['is_below_minus_3'].astype(int)

weekly_df['is_30plus'] = weekly_df['pdk']>=30
weekly_df['is_30plus'] = weekly_df['is_30plus'].astype(int)

weekly_df['is_20plus'] = weekly_df['pdk']>=20
weekly_df['is_20plus'] = weekly_df['is_20plus'].astype(int)

# Order the weekly df by user id and week
weekly_df.sort_values(['id', 'week'], inplace = True)


tmp = df.copy()
tmp = tmp[['id', 'cr']]
tmp['cr'] = tmp['cr'].astype(float)
tmp.rename(columns={"cr": "credits"}, inplace = True)
tmp = pd.merge(left = tmp, right = weekly_df, how = 'inner', left_on = 'id', right_on = 'id')

tmp['is_credit_plus'] = tmp['pdk']>tmp['credits']
tmp['is_credit_plus'] = tmp['is_credit_plus'].astype(int)


#isPlus
player_iscreditsplus = tmp.groupby(['id'], as_index = False)['is_credit_plus'].mean()
player_iscreditsplus.columns = ['id', 'is_credit_plus']


# Function to calculate downside deviation
def downside_deviation(scores):
    threshold = scores.mean()  # Mean as the threshold (MAR)
    negative_deviations = scores[scores < threshold] - threshold
    return np.sqrt(np.mean(negative_deviations**2))

# Function to calculate upside deviation
def upside_deviation(scores):
    threshold = scores.mean()  # Mean as the threshold (MAR)
    negative_deviations = scores[scores > threshold] - threshold
    return np.sqrt(np.mean(negative_deviations**2))

# Group by player id and calculate downside deviation
player_downside = weekly_df.groupby(['id'], as_index = False)['pdk'].apply(downside_deviation)
player_downside.columns = ['id', 'downside_deviation']


# Group by player id and calculate downside deviation
player_upside = weekly_df.groupby(['id'], as_index = False)['pdk'].apply(upside_deviation)
player_upside.columns = ['id', 'upside_deviation']

# StDev
player_std = weekly_df.groupby(['id'], as_index = False)['pdk'].std()
player_std.columns = ['id', 'stdev']

# skewness
player_skewness = weekly_df.groupby(['id'], as_index = False)['pdk'].skew()
player_skewness.columns = ['id', 'skewness']

#isPlus
player_isplus = weekly_df.groupby(['id'], as_index = False)['is_plus'].mean()
player_isplus.columns = ['id', 'is_plus']


#is30Plus
player_is30plus = weekly_df.groupby(['id'], as_index = False)['is_30plus'].mean()
player_is30plus.columns = ['id', 'is_30plus']

#is20Plus
player_is20plus = weekly_df.groupby(['id'], as_index = False)['is_20plus'].mean()
player_is20plus.columns = ['id', 'is_20plus']

#is_below_minus_three
player_is_below_minus_3 = weekly_df.groupby(['id'], as_index = False)['is_below_minus_3'].mean()
player_is_below_minus_3.columns = ['id', 'is_below_minus_3']

# EWMA
# Calculate EWMA for each player
weekly_df['ewma_score'] = weekly_df.groupby('id')['pdk'].transform(lambda x: x.ewm(alpha=0.15, adjust=True).mean())

# Get the latest EWMA score for each player
latest_ewma = weekly_df.groupby('id').tail(1)[['id', 'ewma_score']].reset_index(drop=True)

# Merge the stdev
df = pd.merge(left = df, right = player_std, how = "left", left_on = 'id', right_on = 'id')

# Merge downside deviation
df = pd.merge(left = df, right = player_downside, how = "left", left_on = 'id', right_on = 'id')

# Merge upside deviation
df = pd.merge(left = df, right = player_upside, how = "left", left_on = 'id', right_on = 'id')

# Merge the skewness
df = pd.merge(left = df, right = player_skewness, how = "left", left_on = 'id', right_on = 'id')

# Merge is below minus 3
df = pd.merge(left = df, right = player_is_below_minus_3, how = "left", left_on = 'id', right_on = 'id')

# Merge the is plus
df = pd.merge(left = df, right = player_isplus, how = "left", left_on = 'id', right_on = 'id')

# Merge the is credit plus
df = pd.merge(left = df, right = player_iscreditsplus, how = "left", left_on = 'id', right_on = 'id')

# Merge the EWMA
df = pd.merge(left = df, right = latest_ewma, how = "left", left_on = 'id', right_on = 'id')

# Merge is 30 plus
df = pd.merge(left = df, right = player_is30plus, how = "left", left_on = 'id', right_on = 'id')

# Merge is 20 plus
df = pd.merge(left = df, right = player_is20plus, how = "left", left_on = 'id', right_on = 'id')

df['pdk'] = df['pdk'].astype(float)
df['cr'] = df['cr'].astype(float)
df['gp'] = df['gp'].astype(float)
df['above_price'] = df['pdk'] - df['cr']
df['above_ewma'] = df['ewma_score'] - df['cr']
df['pct_above_price'] = df['above_price']/df['cr']
df['pdk_cr_ratio'] = df['pdk']/df['cr']
df['ewma_cr_ratio'] = df['ewma_score']/df['cr']
df['sharpe_ratio'] = df['above_price']/df['stdev']
df['sortino_ratio'] = df['above_price']/df['downside_deviation']
df['upside_ratio'] = df['above_price']/df['upside_deviation']

df = df.loc[df['gp']>=2]

df.to_csv('summary_statistics.csv', index=False)