import React, { useState } from 'react';
import { useAuth } from './context/AuthContext.jsx';
import MainLayout from './components/layout/MainLayout.jsx';
import Login from './pages/Login.jsx';
import Signup from './pages/Signup.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Invoices from './pages/Invoices.jsx';
import PendingReviews from './pages/PendingReviews.jsx';
import Approved from './pages/Approved.jsx';
import Analytics from './pages/Analytics.jsx';
import Documents from './pages/Documents.jsx';
import Settings from './pages/Settings.jsx';
export default function App() {
 const { user, loading } = useAuth(); const [page,setPage]=useState('Dashboard'); const [mode,setMode]=useState('login');
 if(loading) return <div className="loading">Loading BizPilot AI…</div>;
 if(!user) return mode==='login'?<Login onSwitch={()=>setMode('signup')}/>:<Signup onSwitch={()=>setMode('login')}/>;
 const pages={Dashboard:<Dashboard/>,Invoices:<Invoices/>,'Pending Reviews':<PendingReviews/>,Approved:<Approved/>,Analytics:<Analytics/>,Documents:<Documents/>,Settings:<Settings/>};
 return <MainLayout activePage={page} onNavigate={setPage}>{pages[page]}</MainLayout>;
}
