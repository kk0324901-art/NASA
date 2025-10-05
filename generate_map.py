import matplotlib.pyplot as plt
import matplotlib.animation as animation
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.patches import Circle
from matplotlib.animation import HTMLWriter

# Setup figure
fig = plt.figure(figsize=(16, 9))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_global()

# Realistic map: shaded relief
ax.stock_img()
ax.coastlines(resolution='110m', linewidth=0.8, color='black')
ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=0.5, edgecolor='black')
ax.gridlines(draw_labels=True, linewidth=0.3, color='gray', alpha=0.5)
ax.set_title("Interactive Land-Only Green Blooms (All with Info)", fontsize=16, color="green")

# Predefined major cities / regions with info (50+ points)
locations = [
    ("New Delhi, India", 28.6, 77.2, 3, "Capital of India, Population ~31M, Red Fort, India Gate"),
    ("Mumbai, India", 19.0, 72.8, 2.5, "Largest city of India, Bollywood, Gateway of India"),
    ("Beijing, China", 39.9, 116.4, 3, "Capital of China, Population ~21M, Forbidden City, Great Wall nearby"),
    ("Shanghai, China", 31.2, 121.5, 2.5, "Largest city in China, Pudong skyline, financial hub"),
    ("Moscow, Russia", 55.7, 37.6, 3.5, "Capital of Russia, Population ~13M, Kremlin, Red Square"),
    ("Saint Petersburg, Russia", 59.9, 30.3, 3, "Second largest city, canals, Hermitage Museum"),
    ("Madrid, Spain", 40.4, -3.7, 2.5, "Capital of Spain, Population ~6.7M, Prado Museum"),
    ("Barcelona, Spain", 41.4, 2.2, 2.5, "Famous for architecture by Gaudi, Sagrada Familia"),
    ("London, UK", 51.5, -0.1, 3, "Capital of UK, Big Ben, Buckingham Palace, Thames River"),
    ("Paris, France", 48.9, 2.4, 3, "Capital of France, Eiffel Tower, Louvre Museum"),
    ("Rome, Italy", 41.9, 12.5, 2.5, "Capital of Italy, Colosseum, Vatican City"),
    ("Berlin, Germany", 52.5, 13.4, 2.5, "Capital of Germany, Brandenburg Gate, Berlin Wall"),
    ("Washington DC, USA", 38.9, -77.0, 3, "US Capital, White House, Capitol Hill"),
    ("New York City, USA", 40.7, -74.0, 3, "Largest US city, Statue of Liberty, Times Square"),
    ("Los Angeles, USA", 34.0, -118.2, 2.5, "Entertainment hub, Hollywood, Beaches"),
    ("San Francisco, USA", 37.8, -122.4, 2.5, "Golden Gate Bridge, tech hub, Alcatraz Island"),
    ("Cairo, Egypt", 30.0, 31.2, 3, "Capital of Egypt, near Pyramids, Nile River"),
    ("Johannesburg, South Africa", -26.2, 28.0, 2.5, "Largest city in South Africa, Gold mining history"),
    ("Cape Town, South Africa", -33.9, 18.4, 2.5, "Table Mountain, Robben Island"),
    ("Canberra, Australia", -35.3, 149.1, 2, "Capital of Australia, Parliament House"),
    ("Sydney, Australia", -33.9, 151.2, 2.5, "Opera House, Harbour Bridge"),
    ("Melbourne, Australia", -37.8, 144.9, 2.5, "Cultural hub, sports city"),
    ("Tokyo, Japan", 35.7, 139.7, 3, "Capital of Japan, Tokyo Tower, Shibuya Crossing"),
    ("Osaka, Japan", 34.7, 135.5, 2.5, "Famous for cuisine, Osaka Castle"),
    ("Seoul, South Korea", 37.5, 126.9, 2.5, "Capital, Gyeongbokgung Palace, tech hub"),
    ("Bangkok, Thailand", 13.7, 100.5, 2.5, "Capital, Grand Palace, Chao Phraya River"),
    ("Singapore", 1.3, 103.8, 2, "City-state, Marina Bay Sands, Gardens by the Bay"),
    ("Jakarta, Indonesia", -6.2, 106.8, 2.5, "Capital of Indonesia, population ~10M"),
    ("Kuala Lumpur, Malaysia", 3.1, 101.7, 2, "Petronas Towers, Capital city"),
    ("Lagos, Nigeria", 6.5, 3.4, 2.5, "Largest city in Nigeria, economic hub"),
    ("Nairobi, Kenya", -1.3, 36.8, 2, "Capital of Kenya, safari gateway"),
    ("Buenos Aires, Argentina", -34.6, -58.4, 2.5, "Capital of Argentina, tango, Recoleta"),
    ("Sao Paulo, Brazil", -23.5, -46.6, 3, "Largest city in Brazil, economic hub"),
    ("Brasília, Brazil", -15.8, -47.9, 2.5, "Capital of Brazil, planned modernist city"),
    ("Mexico City, Mexico", 19.4, -99.1, 3, "Capital, Aztec heritage, huge metro area"),
    ("Toronto, Canada", 43.7, -79.4, 2.5, "Largest city in Canada, CN Tower"),
    ("Montreal, Canada", 45.5, -73.6, 2.5, "French-speaking city, historic Old Montreal"),
    ("Istanbul, Turkey", 41.0, 29.0, 2.5, "Historic city bridging Europe & Asia"),
    ("Athens, Greece", 37.9, 23.7, 2, "Capital, Acropolis, ancient history"),
    ("Dubai, UAE", 25.2, 55.3, 2, "Modern city, Burj Khalifa, economic hub"),
    ("Riyadh, Saudi Arabia", 24.7, 46.7, 2, "Capital of Saudi Arabia"),
    ("Marrakesh, Morocco", 31.6, -8.0, 2, "Historic city, markets, Medina"),
    ("Tehran, Iran", 35.7, 51.4, 2.5, "Capital of Iran, cultural center"),
    ("Baghdad, Iraq", 33.3, 44.4, 2, "Capital of Iraq"),
    ("Helsinki, Finland", 60.2, 24.9, 2, "Capital of Finland"),
    ("Stockholm, Sweden", 59.3, 18.1, 2, "Capital of Sweden"),
    ("Oslo, Norway", 59.9, 10.7, 2, "Capital of Norway"),
    ("Warsaw, Poland", 52.2, 21.0, 2, "Capital of Poland"),
    ("Lisbon, Portugal", 38.7, -9.1, 2, "Capital of Portugal"),
    ("Bogota, Colombia", 4.6, -74.1, 2.5, "Capital of Colombia, Andes region"),
]

# Create circles
circles = []
for label, lat, lon, max_size, detail in locations:
    circle = Circle((lon, lat), 0.3, color=(0, 1, 0, 0.4),
                    transform=ccrs.PlateCarree(), picker=True)
    circle.info = f"{label}\n{detail}"
    circle.max_size = max_size
    ax.add_patch(circle)
    circles.append(circle)

# Animation for blooming effect
def animate(frame):
    for circle in circles:
        if circle.radius < circle.max_size:
            circle.set_radius(circle.radius + 0.15)
    return circles

ani = animation.FuncAnimation(fig, animate, frames=25, interval=400, repeat=False)

# Hover event for info popup
hover_annotation = ax.annotate(
    "", xy=(0, 0), xytext=(20, 20), textcoords='offset points',
    bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.85),
    arrowprops=dict(arrowstyle="->", color="red")
)
hover_annotation.set_visible(False)

def on_hover(event):
    if event.inaxes != ax:
        hover_annotation.set_visible(False)
        fig.canvas.draw_idle()
        return
    visible = False
    for circle in circles:
        contains, _ = circle.contains(event)
        if contains:
            hover_annotation.xy = (circle.center[0], circle.center[1])
            hover_annotation.set_text(circle.info)
            hover_annotation.set_visible(True)
            visible = True
            break
    if not visible:
        hover_annotation.set_visible(False)
    fig.canvas.draw_idle()

fig.canvas.mpl_connect("motion_notify_event", on_hover)

# --- Save animation as HTML file ---
writer = HTMLWriter(fps=2)
ani.save("static/map_animation.html", writer=writer)

print("✅ Map animation saved to static/map_animation.html")
