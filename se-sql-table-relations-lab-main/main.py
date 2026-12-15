# STEP 0

# SQL Library and Pandas Library
import sqlite3
import pandas as pd

# Connect to the database
conn = sqlite3.connect('data.sqlite')

pd.read_sql("""SELECT * FROM sqlite_master""", conn)

# STEP 1
# Employees who work in the Boston office
df_boston = pd.read_sql("""
    SELECT firstName, jobTitle
    FROM employees
    JOIN offices USING (officeCode)
    WHERE city = 'Boston'
""", conn)

# STEP 2
# Offices with no employees: LEFT JOIN keeps every office,
# and an employee column that is NULL means nobody matched
df_zero_emp = pd.read_sql("""
    SELECT offices.officeCode, offices.city
    FROM offices
    LEFT JOIN employees USING (officeCode)
    WHERE employees.employeeNumber IS NULL
""", conn)

# STEP 3
# All employees with their office city and state (LEFT JOIN keeps employees with no office)
df_employee = pd.read_sql("""
    SELECT firstName, lastName, city, state
    FROM employees
    LEFT JOIN offices USING (officeCode)
    ORDER BY firstName, lastName
""", conn)

# STEP 4
# Customers who have never placed an order
df_contacts = pd.read_sql("""
    SELECT contactFirstName, contactLastName, phone, salesRepEmployeeNumber
    FROM customers
    LEFT JOIN orders USING (customerNumber)
    WHERE orders.orderNumber IS NULL
    ORDER BY contactLastName
""", conn)

# STEP 5
# amount is stored as text, so CAST it to a number before sorting
df_payment = pd.read_sql("""
    SELECT contactFirstName, contactLastName, amount, paymentDate
    FROM customers
    JOIN payments USING (customerNumber)
    ORDER BY CAST(amount AS REAL) DESC
""", conn)

# STEP 6
# Employees whose customers have an average credit limit over 90k
df_credit = pd.read_sql("""
    SELECT employeeNumber, firstName, lastName, COUNT(customerNumber) AS n_customers
    FROM employees
    JOIN customers ON employeeNumber = salesRepEmployeeNumber
    GROUP BY employeeNumber
    HAVING AVG(CAST(creditLimit AS REAL)) > 90000
    ORDER BY n_customers DESC
""", conn)

# STEP 7
# Orders and units sold for each product
df_product_sold = pd.read_sql("""
    SELECT productName,
           COUNT(orderNumber) AS numorders,
           SUM(quantityOrdered) AS totalunits
    FROM products
    JOIN orderdetails USING (productCode)
    GROUP BY productCode
    ORDER BY totalunits DESC
""", conn)

# STEP 8
# How many different customers bought each product (DISTINCT so repeat buyers count once)
df_total_customers = pd.read_sql("""
    SELECT productName, productCode,
           COUNT(DISTINCT customerNumber) AS numpurchasers
    FROM products
    JOIN orderdetails USING (productCode)
    JOIN orders USING (orderNumber)
    GROUP BY productCode
    ORDER BY numpurchasers DESC
""", conn)

# STEP 9
# Number of customers for each office
df_customers = pd.read_sql("""
    SELECT COUNT(customerNumber) AS n_customers, officeCode, offices.city
    FROM offices
    JOIN employees USING (officeCode)
    JOIN customers ON employeeNumber = salesRepEmployeeNumber
    GROUP BY officeCode
    ORDER BY officeCode
""", conn)

# STEP 10
# The subquery finds products ordered by fewer than 20 customers.
# The main query finds the employees whose customers ordered those products.
df_under_20 = pd.read_sql("""
    SELECT DISTINCT employeeNumber, firstName, lastName, offices.city, officeCode
    FROM employees
    JOIN offices USING (officeCode)
    JOIN customers ON employeeNumber = salesRepEmployeeNumber
    JOIN orders USING (customerNumber)
    JOIN orderdetails USING (orderNumber)
    WHERE productCode IN (
        SELECT productCode
        FROM orderdetails
        JOIN orders USING (orderNumber)
        GROUP BY productCode
        HAVING COUNT(DISTINCT customerNumber) < 20
    )
    ORDER BY lastName, firstName
""", conn)

conn.close()
