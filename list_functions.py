from gradio_client import Client

client = Client("yisol/IDM-VTON")

print("Functions exposed by this Space:")
for fn in client.app_functions:
    print(fn)