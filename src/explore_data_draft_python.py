import csv
from pathlib import Path

file_path = Path("data/raw/olist_orders_dataset.csv")
status=set()
count_status_dict = {}
order_ids = set()
duplicate_count = 0 
missing_order_ids=0

with file_path.open(mode="r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    #print(reader.fieldnames)
    for row in reader:
        #status.add(row["order_status"])

        order_status = row["order_status"]
        if order_status not in count_status_dict:
            count_status_dict[order_status]= 1
        else:
            count_status_dict[order_status] =+1 

        order_id=row["order_id"]
        if order_id in order_ids:
            duplicate_count=+1
        else:
            order_ids.add(order_id)
        if order_id.strip()=="": #not order.strip():
            missing_order_ids=+1

print(count_status_dict)
total_orders= sum(count_status_dict.values())
print("Nombre total de commandes: ",total_orders)
print("Commandes uniques: ", len(order_ids))
print("Lignes avec order_id déjà renconctrés: ", duplicate_count)
print("ids manquants", missing_order_ids)
#print(status)
#status={'created', 'approved', 'delivered', 'shipped', 'invoiced', 'processing', 'unavailable', 'canceled'}




