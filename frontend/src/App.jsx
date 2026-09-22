import { Link, Route, Routes } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Comparison from './pages/Comparison';

export default function App() {
  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>Predictive Autoscaling Dashboard</h1>
          <nav>
            <Link to="/">Dashboard</Link>
            <Link to="/comparison">HPA vs Predictive</Link>
          </nav>
        </div>
      </header>
      <main className="main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/comparison" element={<Comparison />} />
        </Routes>
      </main>
      <footer className="footer">
        B.Tech Capstone — Predictive Autoscaling with Load Forecasting
      </footer>
    </div>
  );
}

git init
git add .
git commit -m "Predictive Autoscaling with Load Forecasting"
git branch -M main
git remote add origin https://github.com/2300033467Dheeraj/Predictive-Autoscaling-with-Load-Forecasting.git
git push -u origin main