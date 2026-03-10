Create Database Inventory;
use Inventory;

select * from products;
select * from reorders;
select * from shipments;
select * from stock_entries;
select * from suppliers;

describe reorders;
alter table reorders MODIFY column reorder_date date;
alter table shipments MODIFY column shipment_date date;
alter table stock_entries MODIFY column entry_date date;

-- Total Suppliers
Select count(supplier_id) as Total_Suppliers from suppliers;

-- Total Products
Select count(product_id) as Total_Products from products;

-- Total Categories
Select count(Distinct category) as Total_Categories from products;

-- Total Sales of last 3 months
select round(sum(abs(se.change_quantity)*p.price),2) as Total_Sales_of_3_Months
from products p 
join stock_entries se on p.product_id=se.product_id where change_type="Sale" 
and se.entry_date>=(Select date_sub(Max(entry_date),interval 3 Month) from stock_entries);

-- Total Restock of last 3 months
select round(sum(abs(se.change_quantity)*p.price),2) as Total_Restock_value_of_3_Months
from products p 
join stock_entries se on p.product_id=se.product_id where change_type="Restock" 
and se.entry_date>=(Select date_sub(Max(entry_date),interval 3 Month) from stock_entries);

-- below reoder & No Pending status
select count(*) from products p where p.stock_quantity<p.reorder_level and product_id Not in
(
Select distinct product_id from reorders where status='Pending'
);

-- 7 Suppliers adn their  contact details
select supplier_name, contact_name , email, phone from suppliers


-- 8 Product with their suppliers and current stock
select p.product_name,s.supplier_name , p.stock_quantity, p.reorder_level
from products as p 
join suppliers  s on
p.supplier_id = s.supplier_id
order by p.product_name ASC


-- 9 Product needing reorder
select product_id ,product_name, stock_quantity, reorder_level  from products where stock_quantity<reorder_level


-- 10  Add an new product to the database
delimiter $$
create procedure AddNewProductManualID(
   in p_name varchar(255),
   in p_category  varchar(100),
   in p_price decimal(10,2),
   in p_stock int,
   in p_reorder int,
   in p_supplier int
)
Begin
  declare  new_prod_id int;
  declare  new_shipment_id int;
  declare new_entry_id int;
  
  #make chnages in product table
  #generate the product id
  select max(product_id)+1  into  new_prod_id from products;
  insert into products( product_id,product_name , category, price , stock_quantity, reorder_level, supplier_id)
  values(new_prod_id,p_name,p_category,p_price,p_stock,p_reorder,p_supplier);
  
  
  #make changes in shipment table
  # generate the shipment id
  select max(shipment_id)+1 into new_shipment_id from shipments;
  insert into shipments (shipment_id , product_id , supplier_id , quantity_received, shipment_date)
  values(new_shipment_id,new_prod_id,p_supplier,p_stock, curdate());
  
  
  # make chnages in stock_entries
  select max(entry_id)+1 into new_entry_id from stock_entries;
  insert  into stock_entries(entry_id , product_id , change_quantity , change_type , entry_date)
  values (new_entry_id,new_prod_id, p_stock, "Restock", curdate());
end $$
Delimiter ;

call AddNewProductManualID('Smart Watch', 'Electronics', 99.99,100,25,5)





select * from products where  product_name ="Bettles"
select * from shipments where product_id =202
select * from stock_entries where product_id= 202

-- 11 Product History , [ finding shipment , sales , purchase]
create or replace view product_inventory_history as 
select 
pih.product_id ,
pih.record_type,
pih.record_date,
pih.Quantity,
pih.change_type,
pr.supplier_id
 from 
(
select product_id ,
"Shipment" as record_type,
shipment_date  as record_date,
quantity_received as Quantity,
null change_type
from shipments

union all

select 
product_id ,
"Stock Entry" as record_type,
entry_date as record_date,
change_quantity  as quantity,
change_type
from stock_entries
)pih
join products  pr on pr.product_id= pih.product_id



select * from 
product_inventory_history
where product_id= 123
order by record_date desc


-- 12 Place an reorder
insert into reorders(reorder_id , product_id , reorder_quantity, reorder_date ,status)
select max(reorder_id)+1,  101, 200, curdate(), "ordered" from reorders


select * from stock_entries
select * from shipments 
select * from reorders
select * from products



-- 13  receive reorder
delimiter $$
create procedure  Mark_Reorder_As_Received( in in_reorder_id int)
begin
declare prod_id int;
declare qty int;
declare sup_id int;
declare new_shipment_id int;
declare new_entry_id int;

start Transaction;

# get product_id , quantity  from reorders
select Product_id , reorder_quantity 
into prod_id,qty
from  reorders
where reorder_id = in_reorder_id;

# Get supplier_id from Products
select supplier_id
into sup_id 
from products 
where product_id= prod_id;

# upate reorder table -- Received
update reorders 
set status= "Received"
where reorder_id=in_reorder_id;

# update quantity in product table
update products 
set stock_quantity= stock_quantity+qty
where product_id= prod_id;

# Insert record into shipment table
select max(shipment_id)+1  into new_shipment_id from shipments ;
insert  into shipments(shipment_id , product_id , supplier_id , quantity_received , shipment_date)
values (new_shipment_id, prod_id , sup_id , qty, curdate());

# Insert record into  Restock 
select max(entry_id)+1  into new_entry_id from stock_entries;
insert  into stock_entries(entry_id , product_id , change_quantity , change_type , entry_date)
values(new_entry_id,prod_id, qty , "Restock", curdate());

commit;
End$$ 

set sql_safe_updates=0;

call Mark_Reorder_As_Received(2)