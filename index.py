import React, { useState, useEffect, useRef } from 'react';
import { Plus, Trash2, Droplet, Check, Clock, Trophy, RotateCcw, Sparkles, MessageSquareQuote, Loader2, ScrollText, X, Calendar as CalendarIcon, ChevronLeft, ChevronRight } from 'lucide-react';

// --- Cấu hình âm thanh & Hiệu ứng ---

const successSoundBase64 = "data:audio/wav;base64,UklGRl9vT1BXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU"; 

const playSuccessSound = () => {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const gainNode = ctx.createGain();
    osc.connect(gainNode);
    gainNode.connect(ctx.destination);
    osc.type = 'sine';
    osc.frequency.setValueAtTime(880, ctx.currentTime); 
    osc.frequency.exponentialRampToValueAtTime(1760, ctx.currentTime + 0.1); 
    gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.8);
    osc.start();
    osc.stop(ctx.currentTime + 0.8);
  } catch (e) { console.error(e); }
};

const playWaterSound = (size) => {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const gainNode = ctx.createGain();
    osc.connect(gainNode);
    gainNode.connect(ctx.destination);
    osc.type = 'sine';
    const now = ctx.currentTime;
    if (size === 'small') {
        osc.frequency.setValueAtTime(500, now);
        osc.frequency.exponentialRampToValueAtTime(800, now + 0.1);
        gainNode.gain.setValueAtTime(0.2, now);
        gainNode.gain.exponentialRampToValueAtTime(0.01, now + 0.15);
        osc.start(now);
        osc.stop(now + 0.2);
    } else {
        osc.frequency.setValueAtTime(300, now);
        osc.frequency.exponentialRampToValueAtTime(500, now + 0.2);
        gainNode.gain.setValueAtTime(0.3, now);
        gainNode.gain.exponentialRampToValueAtTime(0.01, now + 0.3);
        osc.start(now);
        osc.stop(now + 0.35);
    }
  } catch (e) { console.error(e); }
};

const fireConfetti = (canvas) => {
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  let particles = [];
  const colors = ['#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff', '#00ffff'];
  for (let i = 0; i < 100; i++) {
    particles.push({
      x: canvas.width / 2,
      y: canvas.height / 2,
      vx: (Math.random() - 0.5) * 20,
      vy: (Math.random() - 1) * 20 - 5,
      color: colors[Math.floor(Math.random() * colors.length)],
      size: Math.random() * 5 + 2,
      life: 100
    });
  }
  const animate = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let activeParticles = false;
    particles.forEach((p) => {
      if (p.life > 0) {
        activeParticles = true;
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.5; 
        p.life--;
        ctx.fillStyle = p.color;
        ctx.fillRect(p.x, p.y, p.size, p.size);
      }
    });
    if (activeParticles) requestAnimationFrame(animate);
    else ctx.clearRect(0, 0, canvas.width, canvas.height); 
  };
  animate();
};

// --- Gemini API Helper ---
const callGemini = async (prompt) => {
  // 👇👇👇 DÁN MÃ API KEY CỦA BẠN VÀO GIỮA 2 DẤU NGOẶC KÉP BÊN DƯỚI 👇👇👇
  const apiKey = "AIzaSyBbUdOU70qBPs8QJRp-Sm3OIS1skvK11zo"; 
  // 👆👆👆 VÍ DỤ: const apiKey = "AIzaSyD.....";
  
  const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`;
  const payload = { contents: [{ parts: [{ text: prompt }] }] };
  try {
    const response = await fetch(url, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
    });
    const data = await response.json();
    return data.candidates?.[0]?.content?.parts?.[0]?.text || "";
  } catch (error) { return null; }
};

// --- Dữ liệu danh mục ---
const TAGS = {
  HOUSEWORK: { id: 'housework', label: 'Việc nhà', color: 'bg-blue-100 text-blue-700 border-blue-200' },
  STUDY: { id: 'study', label: 'Học tập', color: 'bg-indigo-100 text-indigo-700 border-indigo-200' },
  SPORTS: { id: 'sports', label: 'Thể thao', color: 'bg-orange-100 text-orange-700 border-orange-200' },
  PERSONAL: { id: 'personal', label: 'Cá nhân', color: 'bg-green-100 text-green-700 border-green-200' },
};

// --- Helper Date Functions ---
const getStartOfWeek = (date) => {
  const d = new Date(date);
  const day = d.getDay();
  const diff = d.getDate() - day + (day === 0 ? -6 : 1); // adjust when day is sunday
  return new Date(d.setDate(diff));
};

const formatDateISO = (date) => date.toISOString().split('T')[0]; // YYYY-MM-DD

const App = () => {
  // --- State ---
  const [tasks, setTasks] = useState(() => {
    const saved = localStorage.getItem('myTasks');
    return saved ? JSON.parse(saved) : [];
  });
  
  const [newTask, setNewTask] = useState('');
  const [newTime, setNewTime] = useState('');
  const [newDate, setNewDate] = useState(formatDateISO(new Date())); // Default today
  const [newTag, setNewTag] = useState('housework');
  
  const [waterIntake, setWaterIntake] = useState(() => {
    const saved = localStorage.getItem('myWater');
    return saved ? parseInt(saved) : 0;
  });

  const [isAiLoading, setIsAiLoading] = useState(false);
  const [aiMessage, setAiMessage] = useState(null); 
  const [reviewData, setReviewData] = useState(null);
  const [currentWeekStart, setCurrentWeekStart] = useState(getStartOfWeek(new Date()));

  const WATER_GOAL = 2000; 
  const canvasRef = useRef(null);

  // --- Effects ---
  useEffect(() => { localStorage.setItem('myTasks', JSON.stringify(tasks)); }, [tasks]);
  useEffect(() => { localStorage.setItem('myWater', waterIntake.toString()); }, [waterIntake]);

  // --- Handlers ---
  const addTask = (e) => {
    e?.preventDefault();
    if (!newTask.trim() || !newTime || !newDate) return;

    const task = {
      id: Date.now(),
      text: newTask,
      time: newTime,
      date: newDate, // Store date
      tag: newTag,
      completed: false,
    };

    setTasks([...tasks, task].sort((a, b) => {
        if (a.date !== b.date) return a.date.localeCompare(b.date);
        return a.time.localeCompare(b.time);
    }));
    setNewTask('');
  };

  const handleAiBreakdown = async (e) => {
    e.preventDefault();
    if (!newTask.trim()) return;
    setIsAiLoading(true);
    const startAt = newTime || "08:00";
    // Prompt AI
    const prompt = `Đầu việc: "${newTask}" dự kiến làm ngày ${newDate} lúc ${startAt}. Chia nhỏ thành 3-5 bước. 
    Trả về JSON Array: [{"text":"", "time":"HH:mm", "tag":""}]`;
    try {
      const result = await callGemini(prompt);
      if (result) {
        const cleanedResult = result.replace(/```json/g, '').replace(/```/g, '').trim();
        const subTasks = JSON.parse(cleanedResult);
        if (Array.isArray(subTasks)) {
          const createdTasks = subTasks.map((st, index) => ({
            id: Date.now() + index,
            text: st.text, 
            time: st.time, 
            date: newDate, // Use selected date
            tag: st.tag || newTag, 
            completed: false
          }));
          setTasks(prev => [...prev, ...createdTasks].sort((a, b) => {
            if (a.date !== b.date) return a.date.localeCompare(b.date);
            return a.time.localeCompare(b.time);
          }));
          setNewTask(''); 
        }
      }
    } catch (e) { console.error(e); } finally { setIsAiLoading(false); }
  };

  const handleAiMotivation = async () => {
    setIsAiLoading(true);
    const completedCount = tasks.filter(t => t.completed).length;
    const prompt = `Người dùng xong ${completedCount}/${tasks.length} việc, uống ${waterIntake}ml nước. Nhận xét ngắn hài hước.`;
    try {
        const result = await callGemini(prompt);
        if (result) setAiMessage(result);
    } catch(e){} finally { setIsAiLoading(false); }
  };

  const handleAiDailyReview = async () => {
    setIsAiLoading(true);
    const todayStr = formatDateISO(new Date());
    // Filter tasks for today only for the review
    const todaysTasks = tasks.filter(t => t.date === todayStr);
    const completedTasks = todaysTasks.filter(t => t.completed).map(t => t.text).join(", ");
    
    const prompt = `Dữ liệu hôm nay (${todayStr}): Việc đã làm: ${completedTasks}. Nước: ${waterIntake}ml. JSON: {"title": "Danh hiệu RPG hài", "review": "2 câu"}`;
    try {
        const result = await callGemini(prompt);
        if (result) {
             const data = JSON.parse(result.replace(/```json/g, '').replace(/```/g, '').trim());
             setReviewData(data);
        }
    } catch(e){} finally { setIsAiLoading(false); }
  };

  const toggleTask = (id) => {
    setTasks(tasks.map(task => {
      if (task.id === id) {
        const isCompleting = !task.completed;
        if (isCompleting) { playSuccessSound(); fireConfetti(canvasRef.current); }
        return { ...task, completed: isCompleting };
      }
      return task;
    }));
  };
  
  const deleteTask = (id) => setTasks(tasks.filter(t => t.id !== id));
  const addWater = (amount) => { playWaterSound(amount === 250 ? 'small' : 'big'); setWaterIntake(prev => Math.min(prev + amount, WATER_GOAL + 500)); };
  const resetDay = () => { if(confirm("Reset hôm nay?")) { setWaterIntake(0); }};
  const getProgressColor = () => { const p = (waterIntake/WATER_GOAL)*100; return p<30?'bg-blue-400':p<70?'bg-blue-500':'bg-blue-600'; };

  // Calendar Nav
  const nextWeek = () => { const d = new Date(currentWeekStart); d.setDate(d.getDate() + 7); setCurrentWeekStart(d); };
  const prevWeek = () => { const d = new Date(currentWeekStart); d.setDate(d.getDate() - 7); setCurrentWeekStart(d); };

  // Generate Week Days
  const weekDays = Array.from({ length: 7 }).map((_, i) => {
    const d = new Date(currentWeekStart);
    d.setDate(d.getDate() + i);
    return {
        dateObj: d,
        dateStr: formatDateISO(d),
        dayName: new Intl.DateTimeFormat('vi-VN', { weekday: 'short' }).format(d),
        displayDate: new Intl.DateTimeFormat('vi-VN', { day: '2-digit', month: '2-digit' }).format(d),
    };
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-50 py-8 px-4 relative font-sans">
      <canvas ref={canvasRef} className="fixed top-0 left-0 w-full h-full pointer-events-none z-50" />

      {/* Modals */}
      {aiMessage && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-[60] p-4 animate-in fade-in duration-200">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full shadow-2xl">
             <div className="flex justify-between items-start mb-3"><div className="flex items-center gap-3 text-indigo-600"><MessageSquareQuote size={24} /><h3 className="font-bold text-lg">AI Coach</h3></div><button onClick={() => setAiMessage(null)}><X size={20}/></button></div>
             <p className="text-gray-700 text-lg italic leading-relaxed mb-6">"{aiMessage}"</p>
             <button onClick={() => setAiMessage(null)} className="w-full bg-indigo-100 text-indigo-700 py-2 rounded-xl font-medium">Đã rõ!</button>
          </div>
        </div>
      )}
      {reviewData && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-[70] p-4">
          <div className="bg-gradient-to-br from-indigo-900 to-purple-900 text-white rounded-2xl p-1 max-w-md w-full shadow-2xl border border-purple-400/30">
             <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 relative overflow-hidden">
                <div className="flex justify-center mb-4"><Trophy size={48} className="text-yellow-400" /></div>
                <h1 className="text-center text-2xl font-bold text-white mb-6">{reviewData.title}</h1>
                <p className="text-indigo-100 text-center mb-6">"{reviewData.review}"</p>
                <button onClick={() => setReviewData(null)} className="w-full bg-yellow-500 text-indigo-900 font-bold py-3 rounded-xl">Đóng</button>
             </div>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto space-y-6"> {/* Increased width for Calendar */}
        
        {/* Header */}
        <div className="flex flex-col md:flex-row justify-between items-center bg-white p-6 rounded-2xl shadow-sm gap-4">
          <div><h1 className="text-2xl font-bold text-gray-800">Quản Lý Bản Thân</h1><p className="text-gray-500 text-sm">{new Date().toLocaleDateString('vi-VN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</p></div>
          <div className="flex gap-2">
            <button onClick={handleAiMotivation} disabled={isAiLoading} className="bg-blue-50 text-blue-600 px-3 py-2 rounded-xl flex gap-1 items-center"><MessageSquareQuote size={18}/> <span className="hidden md:inline">Coach</span></button>
            <button onClick={handleAiDailyReview} disabled={isAiLoading} className="bg-purple-600 text-white px-3 py-2 rounded-xl flex gap-1 items-center"><ScrollText size={18}/> <span className="hidden md:inline">Review</span></button>
            <button onClick={resetDay} className="bg-gray-50 text-gray-400 p-2 rounded-xl"><RotateCcw size={20}/></button>
          </div>
        </div>

        {/* Water Tracker */}
        <div className="bg-white p-6 rounded-2xl shadow-sm border-l-4 border-blue-500 max-w-2xl mx-auto"><div className="flex justify-between mb-4"><h2 className="font-bold text-gray-800 flex gap-2"><Droplet className="text-blue-500"/> Uống Nước</h2><span className="text-blue-600 font-bold">{waterIntake}/{WATER_GOAL}ml</span></div><div className="w-full bg-gray-100 rounded-full h-4 mb-4"><div className={`h-4 rounded-full transition-all ${getProgressColor()}`} style={{ width: `${Math.min((waterIntake/WATER_GOAL)*100,100)}%` }}></div></div><div className="flex gap-3"><button onClick={()=>addWater(250)} className="flex-1 bg-blue-50 text-blue-600 py-2 rounded-xl">+250ml</button><button onClick={()=>addWater(500)} className="flex-1 bg-blue-100 text-blue-700 py-2 rounded-xl">+500ml</button></div></div>

        {/* Add Task (Updated with Date Picker) */}
        <div className="bg-white p-6 rounded-2xl shadow-sm max-w-2xl mx-auto">
            <div className="flex justify-between items-center mb-4"><h2 className="font-bold text-gray-800 flex items-center gap-2"><div className="bg-indigo-100 p-2 rounded-lg"><Plus size={20} className="text-indigo-600"/></div> Thêm Việc</h2><div className="hidden md:flex items-center gap-1 text-xs font-medium text-purple-600 bg-purple-50 px-3 py-1.5 rounded-full"><Sparkles size={12} /> Đũa Thần</div></div>
            <div className="grid grid-cols-1 md:grid-cols-12 gap-3">
                <div className="md:col-span-12"><input type="text" placeholder="Nhập tên công việc..." value={newTask} onChange={(e) => setNewTask(e.target.value)} className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 outline-none focus:ring-2 focus:ring-indigo-300"/></div>
                <div className="md:col-span-4"><input type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)} className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 outline-none focus:ring-2 focus:ring-indigo-300"/></div>
                <div className="md:col-span-3"><input type="time" value={newTime} onChange={(e) => setNewTime(e.target.value)} className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 outline-none focus:ring-2 focus:ring-indigo-300"/></div>
                <div className="md:col-span-3"><select value={newTag} onChange={(e) => setNewTag(e.target.value)} className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 outline-none">{Object.values(TAGS).map(tag => (<option key={tag.id} value={tag.id}>{tag.label}</option>))}</select></div>
                <div className="md:col-span-2 flex gap-2"><button onClick={handleAiBreakdown} disabled={isAiLoading || !newTask} className="flex-1 bg-purple-50 text-purple-600 rounded-xl hover:bg-purple-100 flex items-center justify-center border border-purple-200" title="AI Chia nhỏ">{isAiLoading?<Loader2 className="animate-spin"/>:<Sparkles/>}</button><button onClick={addTask} className="flex-1 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 flex items-center justify-center" title="Thêm"><Plus/></button></div>
            </div>
        </div>

        {/* ✨ Weekly Calendar View */}
        <div className="bg-white p-4 rounded-2xl shadow-sm">
           <div className="flex items-center justify-between mb-6 border-b pb-4">
              <div className="flex items-center gap-2 text-indigo-800 font-bold text-xl">
                  <CalendarIcon /> Lịch Công Việc
              </div>
              <div className="flex items-center gap-4">
                  <button onClick={prevWeek} className="p-2 hover:bg-gray-100 rounded-full"><ChevronLeft/></button>
                  <span className="font-medium text-gray-600">
                      {weekDays[0].displayDate} - {weekDays[6].displayDate}
                  </span>
                  <button onClick={nextWeek} className="p-2 hover:bg-gray-100 rounded-full"><ChevronRight/></button>
              </div>
           </div>

           <div className="grid grid-cols-1 md:grid-cols-7 gap-4">
              {weekDays.map((day) => {
                  // Filter tasks for this day
                  const dayTasks = tasks.filter(t => t.date === day.dateStr);
                  const isToday = day.dateStr === formatDateISO(new Date());

                  return (
                      <div key={day.dateStr} className={`min-h-[200px] flex flex-col rounded-xl border ${isToday ? 'border-indigo-500 bg-indigo-50/30' : 'border-gray-200 bg-gray-50'}`}>
                          {/* Day Header */}
                          <div className={`p-2 text-center border-b ${isToday ? 'bg-indigo-100 text-indigo-800' : 'bg-gray-100 text-gray-600'} rounded-t-xl`}>
                              <div className="text-xs uppercase font-bold opacity-70">{day.dayName}</div>
                              <div className="text-lg font-bold">{day.displayDate}</div>
                          </div>

                          {/* Tasks Container */}
                          <div className="p-2 flex-1 flex flex-col gap-2">
                              {dayTasks.length === 0 ? (
                                  <div className="flex-1 flex items-center justify-center text-gray-300 text-xs italic">Trống</div>
                              ) : (
                                  dayTasks.map(task => {
                                      const tagInfo = Object.values(TAGS).find(t => t.id === task.tag) || TAGS.HOUSEWORK;
                                      return (
                                          <div key={task.id} className={`bg-white p-2 rounded-lg shadow-sm border-l-4 ${tagInfo.color.replace('bg-', 'border-').split(' ')[0]} relative group`}>
                                              <div className="flex justify-between items-start">
                                                  <span className="text-[10px] font-bold text-gray-400">{task.time}</span>
                                                  <button onClick={() => deleteTask(task.id)} className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500"><Trash2 size={12}/></button>
                                              </div>
                                              <div 
                                                onClick={() => toggleTask(task.id)}
                                                className={`text-xs font-medium mt-1 cursor-pointer hover:text-indigo-600 transition-colors ${task.completed ? 'line-through text-gray-400' : 'text-gray-800'}`}
                                              >
                                                  {task.text}
                                              </div>
                                              {task.completed && <div className="absolute bottom-1 right-1 text-green-500"><Check size={12}/></div>}
                                          </div>
                                      )
                                  })
                              )}
                          </div>
                      </div>
                  );
              })}
           </div>
        </div>

      </div>
    </div>
  );
};

export default App;
