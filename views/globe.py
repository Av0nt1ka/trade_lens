import streamlit as st
import globe3d
from ui import *

bar("GLOBE", "YEARLY TRADE VALUES. NOT LIVE SHIP TRACKING")
st.title("Spin India's trade")
globe3d.show(height=620)
st.caption("Arcs join country centres and aren't shipping routes. Dotted lanes are simplified typical routes. "
           "Only coastlines are drawn, so the map makes no statement about any border. "
           "3D drawing: three.js. Coastlines: Natural Earth.")
foot()
