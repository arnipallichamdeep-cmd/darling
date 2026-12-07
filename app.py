from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# 6 Parking Slots: Left side (1, 2, 3) and Right side (4, 5, 6)
# False = Available (Bright Green), True = Occupied (Vibrant Red)
parking_slots = {
    1: False, 2: False, 3: False,
    4: False, 5: False, 6: False
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ParkSmart | Live Navigation Map</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- QR Code Generation Library -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
    <style>
        /* Glowing animated navigation line for crystal clear routing */
        .nav-line {
            stroke-dasharray: 10;
            animation: dashMove 0.8s linear infinite;
            filter: drop-shadow(0 0 8px rgba(6, 182, 212, 0.9));
        }
        @keyframes dashMove {
            to { stroke-dashoffset: -20; }
        }
    </style>
</head>
<body class="bg-slate-50 text-slate-800 font-sans min-h-screen flex flex-col items-center justify-center p-3">

    <!-- Professional Presentation Frame -->
    <div class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-200 overflow-hidden flex flex-col">
        
        <!-- Bright Header Bar -->
        <header class="bg-white px-5 py-3 border-b border-slate-100 flex justify-between items-center shadow-xs">
            <div>
                <h1 class="text-sm font-extrabold text-slate-900 tracking-tight">Park<span class="text-sky-600">Smart</span></h1>
                <p class="text-[9px] uppercase tracking-widest text-slate-400 font-bold">Autonomous Guidance</p>
            </div>
            
            <!-- Quick Entrance QR Toggle Button -->
            <button onclick="toggleQRModal()" class="bg-sky-50 border border-sky-100 hover:bg-sky-100 text-sky-700 text-xs font-bold px-3 py-1.5 rounded-xl transition flex items-center gap-1.5">
                <span>📱 Gate QR</span>
            </button>

            <div class="bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-bold px-3 py-1.5 rounded-xl">
                Free: <span id="free-count">6</span>/6
            </div>
        </header>

        <!-- Hidden Entrance QR Modal / Banner (Appears when clicking 'Gate QR') -->
        <div id="qr-modal" class="hidden bg-slate-900/40 backdrop-blur-xs p-4 border-b border-slate-200 flex flex-col items-center justify-center">
            <div class="bg-white p-4 rounded-2xl shadow-lg border border-slate-200 text-center max-w-xs w-full">
                <div class="flex justify-between items-center mb-2">
                    <h3 class="text-xs font-bold text-slate-900 uppercase tracking-wider">Entrance Gate QR</h3>
                    <button onclick="toggleQRModal()" class="text-slate-400 hover:text-slate-600 font-bold text-sm">✕</button>
                </div>
                <p class="text-[11px] text-slate-400 mb-3">Scan this with another phone to open map</p>
                <div class="flex justify-center mb-2">
                    <div id="qrcode" class="p-2 bg-white border border-slate-100 rounded-xl inline-block"></div>
                </div>
            </div>
        </div>

        <!-- MAIN MAP SECTION (Directly Visible on Load) -->
        <div id="map-section" class="flex flex-col items-center bg-slate-100 p-4">
            
            <!-- Live Status HUD -->
            <div class="w-full bg-white px-4 py-2.5 rounded-2xl mb-3 flex justify-between items-center shadow-sm border border-slate-200/80">
                <div>
                    <span class="text-[10px] uppercase tracking-wider text-slate-400 font-extrabold block">Active Navigation</span>
                    <span id="target-label" class="text-xs font-bold text-sky-700">Routing to P-01</span>
                </div>
                <div class="flex items-center gap-1.5 bg-sky-50 border border-sky-100 px-3 py-1.5 rounded-xl">
                    <span class="w-2 h-2 rounded-full bg-sky-500 animate-pulse"></span>
                    <span class="text-xs font-bold text-sky-800">Live Sync</span>
                </div>
            </div>

            <!-- 2D Floor Plan SVG Container -->
            <div class="w-full bg-white rounded-2xl p-3 shadow-md border border-slate-200 relative">
                <svg id="parking-svg" viewBox="0 0 340 460" class="w-full h-auto select-none">
                    
                    <!-- Clean Asphalt Road Background -->
                    <rect x="110" y="50" width="120" height="390" fill="#f1f5f9" rx="8"/>
                    <!-- Road center markings -->
                    <line x1="170" y1="60" x2="170" y2="430" stroke="#cbd5e1" stroke-width="2.5" stroke-dasharray="8,8"/>

                    <!-- ENTRANCE GATE SIGNAGE (Top) -->
                    <rect x="115" y="10" width="110" height="35" rx="8" fill="#ffffff" stroke="#e2e8f0" stroke-width="2"/>
                    <text x="170" y="32" text-anchor="middle" font-size="11" font-weight="bold" fill="#475569">ENTRANCE GATE</text>

                    <!-- Realistic Top-Down Small Car Icon -->
                    <g transform="translate(151, 44)">
                        <!-- Main Car Body -->
                        <rect x="0" y="0" width="38" height="54" rx="10" fill="#0ea5e9" stroke="#0284c7" stroke-width="1.5"/>
                        <!-- Front Headlights -->
                        <rect x="4" y="2" width="6" height="3" rx="1" fill="#fef08a"/>
                        <rect x="28" y="2" width="6" height="3" rx="1" fill="#fef08a"/>
                        <!-- Front Windshield -->
                        <path d="M 6 12 L 32 12 L 30 22 L 8 22 Z" fill="#bae6fd" stroke="#0284c7" stroke-width="1"/>
                        <!-- Cabin / Roof Center -->
                        <rect x="8" y="22" width="22" height="18" rx="3" fill="#38bdf8"/>
                        <!-- Rear Windshield -->
                        <path d="M 8 40 L 30 40 L 32 46 L 6 46 Z" fill="#bae6fd" stroke="#0284c7" stroke-width="1"/>
                        <!-- Rear Taillights -->
                        <rect x="4" y="50" width="6" height="2" rx="1" fill="#f43f5e"/>
                        <rect x="28" y="50" width="6" height="2" rx="1" fill="#f43f5e"/>
                    </g>

                    <!-- LEFT SIDE SLOTS (P-01, P-02, P-03) -->
                    <g onclick="selectSlot(1)" class="cursor-pointer">
                        <rect id="slot-box-1" x="12" y="115" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="61" y="153" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-01</text>
                        <text id="slot-text-1" x="61" y="171" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <g onclick="selectSlot(2)" class="cursor-pointer">
                        <rect id="slot-box-2" x="12" y="215" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="61" y="253" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-02</text>
                        <text id="slot-text-2" x="61" y="271" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <g onclick="selectSlot(3)" class="cursor-pointer">
                        <rect id="slot-box-3" x="12" y="315" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="61" y="353" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-03</text>
                        <text id="slot-text-3" x="61" y="371" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <!-- RIGHT SIDE SLOTS (P-04, P-05, P-06) -->
                    <g onclick="selectSlot(4)" class="cursor-pointer">
                        <rect id="slot-box-4" x="230" y="115" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="279" y="153" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-04</text>
                        <text id="slot-text-4" x="279" y="171" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <g onclick="selectSlot(5)" class="cursor-pointer">
                        <rect id="slot-box-5" x="230" y="215" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="279" y="253" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-05</text>
                        <text id="slot-text-5" x="279" y="271" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <g onclick="selectSlot(6)" class="cursor-pointer">
                        <rect id="slot-box-6" x="230" y="315" width="98" height="82" rx="10" fill="#10b981" stroke="#ffffff" stroke-width="3"/>
                        <text x="279" y="353" text-anchor="middle" font-size="15" font-weight="extrabold" fill="#ffffff">P-06</text>
                        <text id="slot-text-6" x="279" y="371" text-anchor="middle" font-size="10" font-weight="bold" fill="#ffffff">AVAILABLE</text>
                    </g>

                    <!-- GLOWING CYAN ROUTING PATH -->
                    <polyline id="nav-route" points="170,98 170,156 110,156" 
                        fill="none" stroke="#06b6d4" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" class="nav-line"/>
                    
                    <!-- Destination Pin Indicator -->
                    <circle id="nav-dot" cx="110" cy="156" r="8" fill="#ffffff" stroke="#0891b2" stroke-width="3"/>
                </svg>
            </div>

            <p class="text-[11px] text-slate-500 mt-2 text-center font-medium">
                💡 Tip: Tap any <span class="text-emerald-600 font-bold">Green</span> slot to manually override route
            </p>
        </div>
    </div>

    <script>
        let currentSlots = {1: false, 2: false, 3: false, 4: false, 5: false, 6: false};
        let selectedTargetSlot = null;

        // Path coordinates from entry car (170, 98) to each slot
        const slotCoordinates = {
            1: { points: "170,98 170,156 110,156", dotX: 110, dotY: 156 },
            2: { points: "170,98 170,256 110,256", dotX: 110, dotY: 256 },
            3: { points: "170,98 170,356 110,356", dotX: 110, dotY: 356 },
            4: { points: "170,98 170,156 230,156", dotX: 230, dotY: 156 },
            5: { points: "170,98 170,256 230,256", dotX: 230, dotY: 256 },
            6: { points: "170,98 170,356 230,356", dotX: 230, dotY: 356 }
        };

        // Automatically Generate Entrance QR Code on Page Load with your Network IP
        window.addEventListener('DOMContentLoaded', () => {
            const currentUrl = "http://10.45.218.234:5000/";
            const qrContainer = document.getElementById("qrcode");
            qrContainer.innerHTML = ""; 
            new QRCode(qrContainer, {
                text: currentUrl,
                width: 130,
                height: 130,
                colorDark: "#0f172a",
                colorLight: "#ffffff",
                correctLevel: QRCode.CorrectLevel.H
            });
            fetchParkingData();
            setInterval(fetchParkingData, 1000);
        });

        function toggleQRModal() {
            const modal = document.getElementById('qr-modal');
            modal.classList.toggle('hidden');
        }

        function selectSlot(slotNum) {
            if (!currentSlots[slotNum]) {
                selectedTargetSlot = slotNum;
                updateNavigation();
            }
        }

        function updateNavigation() {
            if (!selectedTargetSlot || currentSlots[selectedTargetSlot]) {
                selectedTargetSlot = null;
                for (let i = 1; i <= 6; i++) {
                    if (!currentSlots[i]) {
                        selectedTargetSlot = i;
                        break;
                    }
                }
            }

            const routeLine = document.getElementById('nav-route');
            const routeDot = document.getElementById('nav-dot');
            const label = document.getElementById('target-label');

            if (selectedTargetSlot) {
                const coords = slotCoordinates[selectedTargetSlot];
                routeLine.setAttribute('points', coords.points);
                routeDot.setAttribute('cx', coords.dotX);
                routeDot.setAttribute('cy', coords.dotY);
                routeLine.style.display = 'block';
                routeDot.style.display = 'block';
                label.innerText = `Routing to P-0${selectedTargetSlot}`;
                label.className = "text-xs font-bold text-sky-700";
            } else {
                routeLine.style.display = 'none';
                routeDot.style.display = 'none';
                label.innerText = "Parking Lot Full";
                label.className = "text-xs font-bold text-rose-600";
            }
        }

        async function fetchParkingData() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                currentSlots = data.slots;
                
                let freeCount = 0;
                for (let i = 1; i <= 6; i++) {
                    const occupied = currentSlots[i];
                    if (!occupied) freeCount++;

                    const box = document.getElementById(`slot-box-${i}`);
                    const txt = document.getElementById(`slot-text-${i}`);

                    if (occupied) {
                        box.setAttribute('fill', '#f43f5e'); // Vibrant Red for occupied
                        txt.textContent = 'OCCUPIED';
                    } else {
                        box.setAttribute('fill', '#10b981'); // Bright Emerald for available
                        txt.textContent = 'AVAILABLE';
                    }
                }

                document.getElementById('free-count').innerText = freeCount;
                updateNavigation();
            } catch (err) {
                console.error("Sync error:", err);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({"slots": parking_slots})

@app.route('/api/update', methods=['POST'])
def update_slot():
    data = request.get_json()
    if not data or 'slot' not in data or 'occupied' not in data:
        return jsonify({"error": "Invalid payload"}), 400
    
    slot_num = int(data['slot'])
    if slot_num in parking_slots:
        parking_slots[slot_num] = bool(data['occupied'])
        return jsonify({"status": "success"}), 200
    return jsonify({"error": "Slot out of range (1-6)"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)