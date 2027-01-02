from common import *

for i, final, ed, key in sql(NURIA, """
        SELECT m._id, m.text_data, e.edited_timestamp, m.key_id
        FROM message_edit_info e
        JOIN message m ON m._id = e.message_row_id"""):
    print(i, "edited at", stamp(ms(ed)))
    print("  now:   ", final)
    for j, d, txt in sql(NURIA, f"""
            SELECT q.message_row_id, m.timestamp, q.text_data
            FROM message_quoted q JOIN message m
            ON m._id = q.message_row_id WHERE q.key_id = '{key}'"""):
        print("  quoted in", j, stamp(ms(d)))
        print("  before:", txt)
