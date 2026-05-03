import { useState, useEffect } from 'react';
import { CalendarDays, Clock, IndianRupee, CheckCircle, XCircle, Download, Users } from 'lucide-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function Dashboard({ user }) {
  const isHR = user?.role === 'hr' || user?.role === 'admin';
  const token = localStorage.getItem('token');
  const [analytics, setAnalytics] = useState({});
  const [pendingLeaves, setPendingLeaves] = useState([]);
  
  useEffect(() => {
    fetch('http://127.0.0.1:8888/analytics/', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
      .then(res => res.json())
      .then(data => setAnalytics(data));

    if (isHR) {
      fetch('http://127.0.0.1:8888/leave/', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
        .then(res => res.json())
        .then(data => setPendingLeaves(data.filter(l => l.status === 'Pending')));
    }
  }, [isHR, token]);

  const handleLeaveAction = async (id, action) => {
    await fetch(`http://127.0.0.1:8888/leave/${id}/${action}`, {
      method: 'PUT',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    setPendingLeaves(prev => prev.filter(l => l.id !== id));
    // Refresh analytics
    fetch('http://127.0.0.1:8888/analytics/', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
      .then(res => res.json())
      .then(data => setAnalytics(data));
  };

  const downloadSalarySlip = async () => {
    const response = await fetch('http://127.0.0.1:8888/salary/2026-04/pdf', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if(response.ok) {
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'salary_slip_2026-04.pdf';
      a.click();
    } else {
      alert("Failed to download salary slip");
    }
  };

  const COLORS = ['#3b82f6', '#10b981', '#ef4444', '#f59e0b'];

  return (
    <div>
      <div style={{ marginBottom: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h3 style={{ fontSize: '1.8rem', fontWeight: 600, color: 'var(--primary)', marginBottom: '0.5rem' }}>
            Overview
          </h3>
          <p style={{ color: 'var(--text-muted)' }}>
            {isHR ? 'Company-wide HR metrics and approvals.' : 'Your personal HR summary.'}
          </p>
        </div>
        {!isHR && (
           <button className="btn" onClick={downloadSalarySlip}>
             <Download size={18} /> Download Salary Slip
           </button>
        )}
      </div>

      <div className="dashboard-grid">
        <div className="glass-panel card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h4 style={{ color: 'var(--text-muted)' }}>{isHR ? 'Total Employees' : 'Attendance'}</h4>
            {isHR ? <Users color="var(--primary)" /> : <Clock color="var(--primary)" />}
          </div>
          <div className="card-value">{isHR ? analytics.total_employees : analytics.attendance_rate}</div>
          <p style={{ color: 'var(--success)', fontSize: '0.875rem' }}>Active Status</p>
        </div>

        <div className="glass-panel card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h4 style={{ color: 'var(--text-muted)' }}>{isHR ? 'Pending Leaves' : 'Leave Balance'}</h4>
            <CalendarDays color="var(--primary)" />
          </div>
          <div className="card-value">{isHR ? analytics.pending_leaves : analytics.leave_balance} {isHR ? '' : 'Days'}</div>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>Requires Action</p>
        </div>

        {isHR ? (
          <div className="glass-panel card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ color: 'var(--text-muted)' }}>Attendance Rate</h4>
              <Clock color="var(--primary)" />
            </div>
            <div className="card-value">{analytics.attendance_rate}</div>
            <p style={{ color: 'var(--success)', fontSize: '0.875rem' }}>Overall Company</p>
          </div>
        ) : (
          <div className="glass-panel card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ color: 'var(--text-muted)' }}>Latest Salary</h4>
              <IndianRupee color="var(--primary)" />
            </div>
            <div className="card-value">₹{analytics.latest_salary?.toLocaleString()}</div>
            <p style={{ color: 'var(--success)', fontSize: '0.875rem' }}>Paid on time</p>
          </div>
        )}
      </div>

      {/* Admin Charts Section */}
      {isHR && analytics.salary_distribution && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginTop: '2rem' }}>
          
          <div className="glass-panel card" style={{ padding: '1.5rem' }}>
            <h4 style={{ marginBottom: '1rem', color: 'var(--primary)' }}>Salary Distribution</h4>
            <div style={{ height: 250 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.salary_distribution}>
                  <XAxis dataKey="name" stroke="var(--text-muted)" />
                  <YAxis stroke="var(--text-muted)" />
                  <Tooltip cursor={{fill: 'rgba(255,255,255,0.1)'}} contentStyle={{ backgroundColor: 'var(--bg-color)', border: '1px solid var(--glass-border)' }} />
                  <Bar dataKey="value" fill="var(--primary)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="glass-panel card" style={{ padding: '1.5rem' }}>
            <h4 style={{ marginBottom: '1rem', color: 'var(--primary)' }}>Attendance & Leave Stats</h4>
            <div style={{ display: 'flex', height: 250 }}>
              <ResponsiveContainer width="50%" height="100%">
                <PieChart>
                  <Pie data={analytics.attendance_stats} cx="50%" cy="50%" innerRadius={40} outerRadius={80} paddingAngle={5} dataKey="value">
                    {analytics.attendance_stats?.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: 'var(--bg-color)', border: '1px solid var(--glass-border)' }} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
              <ResponsiveContainer width="50%" height="100%">
                <PieChart>
                  <Pie data={analytics.leave_stats} cx="50%" cy="50%" innerRadius={40} outerRadius={80} paddingAngle={5} dataKey="value">
                    {analytics.leave_stats?.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[(index + 1) % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: 'var(--bg-color)', border: '1px solid var(--glass-border)' }} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

        </div>
      )}

      {isHR && pendingLeaves.length > 0 && (
        <div className="glass-panel" style={{ marginTop: '2rem', padding: '1.5rem' }}>
          <h4 style={{ marginBottom: '1rem', color: 'var(--primary)' }}>Action Required: Leave Approvals</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {pendingLeaves.map(leave => (
              <div key={leave.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px' }}>
                <div>
                  <strong>Employee ID: {leave.user_id}</strong>
                  <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--text-muted)' }}>Reason: {leave.reason} | Date: {leave.date}</p>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button className="btn" style={{ background: 'var(--success)', padding: '0.5rem 1rem' }} onClick={() => handleLeaveAction(leave.id, 'approve')}>
                    <CheckCircle size={18} /> Approve
                  </button>
                  <button className="btn" style={{ background: 'var(--danger)', padding: '0.5rem 1rem' }} onClick={() => handleLeaveAction(leave.id, 'reject')}>
                    <XCircle size={18} /> Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
