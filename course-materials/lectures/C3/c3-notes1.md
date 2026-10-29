# c3-notes1

Text extracted from `c3-notes1.pdf`. Figures and images are not included.

## Page 1

pandas Cheat Sheet              Table of Contents

This cheat sheet offers a handy reference for essential pandas                    Importing Data                                   Data Cleaning
                                                                                                                                          columns, isnull, notnull, dropna,commands, focused on efficient data manipulation and                            IMPORT, read_csv, read_table, read_excel,
                                                                                   read_sql, read_json, read_html,                                                                                                                                          fillna, astype, replace, rename,
analysis. Using examples from the Fortune 500 Companies                         clipboard, DataFrame                                                                                                                                          set_index, Finding Correlation,
Dataset , it covers key pandas operations such as reading and                                                                              Converting a Column to Datetime
writing data, selecting and filtering DataFrame values, and                        Exporting Data
performing common transformations.                                             to_csv, to_excel, to_sql, to_json,                           Filter, Sort, & Group By
                                                                                   to_html, to_clipboard                                                                                                                                          columns, sort_values, group by,
                                                                                                                                          pivot_table, apply
You'll find easy-to-follow examples for grouping, sorting, and
                                                                             Create Test Objects
aggregating data, as well as calculating statistics like mean,
                                                                                   DataFrame, Series, index                             Join & Combine
correlation, and summary statistics. Whether you're cleaning                                                                              append, concat, join
datasets, analyzing trends, or visualizing data, this cheat sheet                                                                      Working with DataFrames
provides concise instructions to help you navigate pandas’                         Dataframe Basics, DataFrame Values, loc,                 Statistics
                                                                                                                                          describe, mean, corr, count, max,powerful functionality.                                                            iloc, Boolean Masks, Boolean Operators,
                                                                                   Data Exploration, Assigning Values,                                                                                                                                          min, median, std
                                                                                   Boolean Indexing
Designed to be practical and actionable, this guide ensures you
can quickly apply pandas’ versatile data manipulation tools in                  View & Inspect Data
your workflow.                                                                    Frequency Table, Histogram, Vertical Bar
                                                                                   Plot, Horizontal Bar Plot, Line Plot,
                                                                                   Scatter Plot, head, tail, shape, info,
                                                                                   describe, value_counts, apply

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 2

Importing Data                                              Exporting Data

Syntax for    How to use                                              Explained                       Syntax for    How to use                                             Explained

                                                                     Import the library using its
IMPORT         import pandas as pd                                                                 to_csv         df.to_csv(filename)                                   Writes to a CSV file
                                                                       standard alias

read_csv       pd.read_csv(filename)                            Reads from a CSV file               to_excel       df.to_excel(filename)                                 Writes to an Excel file

                                                                 Reads from a delimited text         to_sql         df.to_sql(table_name, connection_object)          Writes to a SQL tableread_table     pd.read_table(filename)
                                                                                                      file (like TSV)

                                                                                                                                                                                           Writes to a file in JSON                                                                                                to_json        df.to_json(filename)
read_excel     pd.read_excel(filename)                          Reads from an Excel file                                                                                                                                                                             format

                                                                 Reads from a SQL table/           to_html        df.to_html(filename)                                  Writes to an HTML tableread_sql       pd.read_sql(query, connection_object)
                                                                     database

                                                                                                     to_clipboard    df.to_clipboard()                                      Writes to the clipboard                                                                 Reads from a JSONread_json      pd.read_json(json_string)
                                                                       formatted string, URL or file

                                                                         Parses an html URL, string or
read_html     pd.read_html(url)
                                                                                                      file and extracts tables to a
                                                                                                          list of dataframes                                                               Create Test Objects

                                                                 Reads the contents of your                                                                                                   Syntax for    How to use                                             Explainedclipboard      pd.read_clipboard()
                                                                          clipboard
                                                                                                                                                                    5 columns and 20 rows of                                                                                                   DataFrame      pd.DataFrame(np.random.rand(20, 5))
                                                                                                                                                    random floats
                                                                 Reads from a dict; keys for
DataFrame      pd.DataFrame(dict)                                                                                                                                                                                       Creates a series from an                                                                columns names, values for           Series          pd.Series(my_list)
                                                                                                                                                                                                           existing list object                                                                      data as lists

                                                                                                          index          df.index = pd.date_range('1900/1/30',            Adds a date index
                                                                                                                      periods=df.shape[0])

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 3

Working with DataFrames

Syntax for   How to use                                              Explained                        Syntax for    How to use                                             Explained

Dataframe                                                      Read a CSV file into a                                                                                             Select the third row, first              f500 = pd.read_csv('f500.csv' , index_col=0 )                                           iloc           third_row_first_col = f500.iloc[2 , 0 ]
Basics                                                         DataFrame                                                                                   column by integer location

                                                                      Return the data type of each                                                                                                                                                                                              Select the second row by              col_types = f500.dtypes                                                                      second_row = f500.iloc[1 ]
                                                              column in a DataFrame                                                                                                                                                                                                  integer location

                                                                      Return the dimensions of a
              dims = f500.shape                                                              Boolean
                                                              DataFrame                                   rev_is_null = f500["revenue_change" ].isnull()   Check for null values in the
                                                                                              Masks                                                                                                                                                           revenue_change column

Selecting                                                                   Select the rank column from              f500["rank"]                                                                                                           rev_change_null = f500[rev_is_null]                  Filtering using Boolean array
DataFrame                                                      f500
Values
              f500[["country", "rank"]]                             Select the country and rank                                                                                                                                                                                                                                 Filter rows where                                                                                                           f500[f500["previous_rank" ].notnull()]
                                                                columns from f500                                                                                                                                                           previous_rank is not null
                                                                             Select the first five rows from              first_five = f500.head(5 )
                                                              f500
                                                                                             Boolean                                                                                                           filter_big_rev_neg_profit = (                      Create a Boolean filter for
loc                                                               Use .loc[] to select rows and      Operators                                                                                                               f500["revenues" ] > 100000) &                 companies with revenues              big_movers = f500.loc[["Aviva" , "HP" ,
                                                                columns from f500 by                                                                                                               (f500["profits" ] < 0)                             greater than 100,000 and              "JD.com", "BHP Billiton"], [ "rank",
                                                                   label―rows are specified first,                                                                     profits less than 0              "previous_rank"]]
                                                                        followed by columns. You can
                                                                                select individual rows/columns
              bottom_companies = f500.loc["National
                                                                          or multiple by passing a list,
              Grid": "AutoNation", [ "rank", "sector",
                                                             and label-based slicing
              "country"]]
                                                                          includes both the start and end
                                                                                    labels.
              revenue_giants = f500.loc[["Apple" ,
              "Industrial & Commercial Bank of China",
              "China Construction Bank", "Agricultural
              Bank of China"], "revenues": "profit_change"]

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 4

Working with DataFrames                                View & Inspect Data

Syntax for    How to use                                             Explained                        Syntax for    How to use                                              Explained

Data           revs = f500["revenues" ]                                                                     Generate summary statistics        Frequency      Series.value_counts()                              Generate a frequency table
                                                                                    for the revenues column in        TableExploration    summary_stats = revs.describe()                                                                                                                                                                   from a Series object
                                                               f500
                                                                                                                                                                            Generate a sorted frequency                                                                                                           Series.value_counts().sort_index()
                                                                                                                                                                                                table from a Series object                                                                 Count the occurrences of each              country_freqs =
                                                                       country in f500                  f500["country"].value_counts()
                                                                                                  Histogram      Series.plot.hist()                                  Generate a histogram from a
                                                                                                                                                           Series object                                                                                                           plt.show()
                                                                         Set the year_foundedAssigning       top5_rank_revenue["year_founded" ] = 0
                                                               column to 0Values
                                                                                                              Vertical Bar                                                                                                           Series.plot.bar()                                   Generate a vertical bar plot
                                                                Update the CEO of Dow             Plot              f500.loc["Dow Chemical", "ceo"] =                                                                                                           plt.show()                                        from a Series object
                                                                    Chemical to Jim Fitterling                       "Jim Fitterling"

                                                                                                    Horizontal                                                                                                           Series.plot.barh()                                  Generate a horizontal bar
Boolean       kr_bool = f500["country" ] == "South Korea"         Filter rows for South Korea        Bar Plot       plt.show()                                                plot from a Series object
Indexing       top_5_kr = f500[kr_bool].head()                 and display the top 5

                                                                                                                  Line Plot                                                             Generate a line plot from a                                                                                                           DataFrame.plot.line(x='col_1', y= 'col_2')
                                                                                                                                                           DataFrame object              f500.loc[f500["previous_rank"] == 0 ,              Replace 0 with NaN in the                       plt.show()
                                                               previous_rank column and                  "previous_rank"] = np.nan
              prev_rank_after =                               shows the top 5 most
                  f500["previous_rank"].value_counts(                                                     common values                   Scatter Plot    DataFrame.plot.scatter(x='col_1', y= 'col_2')     Generate a scatter plot from
                  dropna=False).head()                                                                     plt.show()                                        a DataFrame object

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 5

View & Inspect Data                                       Data Cleaning

Syntax for    How to use                                              Explained                       Syntax for    How to use                                             Explained

head          df.head(n)                                                       First n rows of the DataFrame       columns        df.columns = ['a' , 'b', 'c']                   Renames columns

                                                                                                                                                                    Checks for null Values,tail           df.tail(n)                                               Last n rows of the DataFrame        isnull         pd.isnull()
                                                                                                                                                                                Returns Boolean Array

shape         df.shape()                                   Number of rows and columns       notnull        pd.notnull()                                        Opposite of pd.isnull()

                                                                             Index, Datatype and Memory                                                                                                                                                                     Drops all rows that containinfo           df.info()                                                                                           dropna         df.dropna()
                                                                         information                                                                                                             null values

                                                        Summary statistics for                           df.dropna(axis=1 )                                 Drops all columns thatdescribe       df.describe()
                                                                      numerical columns                                                                                           contain null values

                                                                                                                                                                     Drops all rows have have less
                                                                    Views unique values and                         df.dropna(axis=1, thresh=n)value_counts   s.value_counts(dropna=False )                                                                                                                                                                         than n  non-null values
                                                                      counts

                                                                                                                                                                               Replaces all null values with                                                                 Unique values and counts for        fillna          df.fillna(x)apply          df.apply(pd.Series.value_counts)                                                                                                                                                           x
                                                                                                 all columns

                                                                                                                                                                               Replaces all null values with
                                                                                                           s.fillna(s.mean())
                                                                                                                                                                                 the mean (mean can be
                                                                                                                                                                                       replaced with almost
                                                                                                                                                                  any function from the
                                                                                                                                                                                                                                 statistics section)

                                                                                                                                                                                Converts the datatype of the                                                                                                        astype         s.astype(float)
                                                                                                                                                                                                 Series to float

                                                                                                                                                                               Replaces all values equal to
                                                                                                     replace        s.replace(1, 'one')
                                                                                                                                                                    1 with one

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 6

Data Cleaning                                                              Filter, Sort, & Group By

Syntax for    How to use                                              Explained                       Syntax for    How to use                                             Explained

                                                                       Replaces all 1 with 'one' and                                                                  Rows where the col columnreplace        s.replace([1 , 3 ], ['one' ,'three' ])                                            columns       df[df[col] > 0.5]
                                                                  3 with 'three'                                                                                                                                 is greater than 0.5

                                                                                                                                                 Rows where 0.7 > col >
rename        df.rename(columns=lambda x: x + 1 )               Mass renaming of columns                       df[(df[col] > 0.5) & (df[col] < 0.7)]
                                                                                                                                                           0.5

                                                                                                                                                                                           Sorts values by col1 in              df.rename(columns={'old_name ': 'new_name' })       Selective renaming of              sort_values    df.sort_values(col1)
                                                                                                                                                                            ascending order                                                                columns

                                                                                                                                                                                           Sorts values by col2  in              df.rename(index=lambda x: x + 1 )                 Mass renaming of index                         df.sort_values(col2, ascending=False)
                                                                                                                                                                         descending order

                                                                                                                                                                                           Sorts values by col1  inset_index      df.set_index('column_one')                             Selectively sets the index                        df.sort_values([col1, col2],
                                                                                                                                                                            ascending order then col2
                                                                                                                          ascending=[True, False])
                                                                                                                                                                                                             in descending order
Finding                                                                     Calculate Pearson's r
              f500['revenues'].corr(f500[profits])
Correlation                                                                  correlation between                                                                                                                                                                               Returns a groupby object for                                                                                             groupby       df.groupby(col)
                                                               revenues and profits                                                                                                                                                                                       values from one column

                                                                            Calculate the Pearson's r                                                                                  Returns a groupby object
              f500.corr()                                                                                 df.groupby([col1, col2])
                                                                               correlation matrix between all                                                                                 values from multiple
                                                                columns of f500                                                                                 columns

                                                                                                                                                                               Returns the mean of the
                                                                            Calculate the correlation                        df.groupby(col1)[col2].mean()
              f500.corr()[['revenues' ,                                                                                                                                          values in col2, grouped by
                                                                         matrix for f500 and select the
                           'profits',                                                                                                                                      the values in col1 (mean
                                                                               correlations for the revenues,
                           'assets']]                                                                                                                             can be replaced with almost
                                                                   profits, and assets
                                                                                                                                                                 any function from the
                                                                columns
                                                                                                                                                                                                                                 statistics section)
Converting a                                                          Convert the founding_date              f500['founding_date' ] =                                                                                                                                                                                      Creates a pivot table thatColumn to                                                      column in f500 to datetime        pivot_table     df.pivot_table(index=col1,
              f500.to_datetime(f500['founding_date' ])                                                                                                              groups by col1 and
Datetime                                                              format                                                     values=[col2, col3],
                                                                                                                                                                                                  calculates the mean of col2
                                                                                                                          aggfunc=mean)
                                                                                                                                                        and col3

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide

## Page 7

Filter, Sort, & Group By                                              Statistics

Syntax for    How to use                                              Explained                       Syntax for    How to use                                             Explained

                                                                         Finds the average across all                                                                Summary statistics forgroupby       df.groupby(col1).agg(np.mean)                                                        describe       df.describe()
                                                                columns for every unique                                                                                 numerical columns
                                                              col 1 group
                                                                                                                                                                               Returns the mean of all                                                                                          mean          df.mean()
                                                                           Applies a function across                                                                           columnsapply          df.apply(np.mean)
                                                                  each column
                                                                                                                                                                               Returns the correlation                                                                                             corr          df.corr()
                                                                           Applies a function across                                                                         between columns in a              df.apply(np.max, axis=1 )
                                                                  each row                                                                                        DataFrame

                                                                                                                                                                               Returns the number of non-                                                                                           count         df.count()
                                                                                                                                                                                                           null values in each
    Join & Combine                                                                                                                                   DataFrame column
                                                                                                                                                                               Returns the highest value in                                                                                           max           df.max()
Syntax for    How to use                                              Explained                                                                                                                                                                    each column

                                                               Adds the rows in df1 to the                                                                                                                                                                               Returns the lowest value inappend        df1.append(df2)                                                                    min           df.min()
                                                              end of df2 (number of columns                                                                                                                                                                    each column
                                                                        should be identical)
                                                                                                                                                                               Returns the median of each                                                                                                   median         df.median()
                                                               Adds the columns in df1 to                                                                      columnconcat        pd.concat([df1, df2], axis=1 )
                                                                        the end of df2 (number of
                                                                   rows should be identical)           std           df.std()                                              Returns the standard
                                                                                                                                                                                          deviation of each column
                                                                            SQL-style joins the columnsjoin           df1.join(df2, on=col1, how='inner' )
                                                                                   in df1 with the columns
                                                            on df2 where the rows for
                                                                                col have identical values. how
                                                                  can be one of 'left',
                                                                   'right', 'outer', 'inner'

                    pandas Cheat Sheet                                                                                                                                    Free resources at: dataquest.io/guide
