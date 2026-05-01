import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import LandingPage from './pages/LandingPage';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Profile from './pages/Profile';
import Onboarding from './pages/Onboarding';
import { AuthProvider, useAuth } from './context/AuthContext';

const PrivateRoute = ({ children }) => {
    const { user } = useAuth();
    const location = useLocation();

    if (!user) {
        return <Navigate to="/login" />;
    }

    if (!user.has_completed_onboarding && location.pathname !== '/onboarding') {
        return <Navigate to="/onboarding" />;
    }

    if (user.has_completed_onboarding && location.pathname === '/onboarding') {
        return <Navigate to="/profile" />;
    }

    return children;
};

function App() {
    return (
        <Router>
            <AuthProvider>
                <div className="min-h-screen bg-neutral-900 text-white font-sans selection:bg-purple-500/30">
                    <Routes>
                        <Route path="/" element={<LandingPage />} />
                        <Route path="/login" element={<Login />} />
                        <Route path="/signup" element={<Signup />} />
                        <Route
                            path="/onboarding"
                            element={
                                <PrivateRoute>
                                    <Onboarding />
                                </PrivateRoute>
                            }
                        />
                        <Route
                            path="/profile"
                            element={
                                <PrivateRoute>
                                    <Profile />
                                </PrivateRoute>
                            }
                        />
                    </Routes>
                </div>
            </AuthProvider>
        </Router>
    );
}

export default App;
