import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const Onboarding = () => {
    const { user, API_URL, checkAuth } = useAuth();
    const navigate = useNavigate();
    
    const [name, setName] = useState('');
    const [interests, setInterests] = useState('');
    const [goals, setGoals] = useState('');
    const [communicationStyle, setCommunicationStyle] = useState('Casual');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const token = localStorage.getItem('access_token');
            await axios.post(`${API_URL}/auth/onboarding`, {
                name,
                interests,
                goals,
                communicationStyle
            }, {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            });
            
            // Re-fetch user to get has_completed_onboarding = true
            if (checkAuth) {
                await checkAuth();
            } else {
                window.location.reload(); // Fallback if checkAuth isn't exported
            }
            navigate('/profile');
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to save profile. Please try again.');
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-neutral-900 py-12 px-4 flex justify-center items-center relative overflow-hidden">
            <div className="absolute top-1/4 -right-1/4 w-[500px] h-[500px] bg-purple-600/10 blur-[100px] rounded-full pointer-events-none" />
            
            <div className="w-full max-w-2xl bg-white/5 border border-white/10 rounded-2xl p-8 backdrop-blur-md relative z-10 shadow-2xl">
                <div className="mb-8 text-center">
                    <h1 className="text-3xl font-bold mb-2">Welcome to Echo! 🚀</h1>
                    <p className="text-neutral-400">Let's set up your AI companion. Tell us a bit about yourself so Echo knows how to best serve you.</p>
                </div>

                {error && (
                    <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-center">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-6">
                    <div>
                        <label className="block text-sm font-medium text-neutral-300 mb-2">What should Echo call you?</label>
                        <input
                            type="text"
                            required
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50"
                            placeholder="Your name or nickname"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-neutral-300 mb-2">What are your main interests?</label>
                        <textarea
                            required
                            value={interests}
                            onChange={(e) => setInterests(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50 h-24"
                            placeholder="e.g., Coding, reading sci-fi, learning languages..."
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-neutral-300 mb-2">What are your current goals?</label>
                        <textarea
                            required
                            value={goals}
                            onChange={(e) => setGoals(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50 h-24"
                            placeholder="e.g., Improving productivity, managing stress, learning a new framework..."
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-neutral-300 mb-2">Preferred Communication Style</label>
                        <select
                            value={communicationStyle}
                            onChange={(e) => setCommunicationStyle(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50"
                        >
                            <option value="Casual & Friendly">Casual & Friendly</option>
                            <option value="Professional & Direct">Professional & Direct</option>
                            <option value="Humorous & Witty">Humorous & Witty</option>
                            <option value="Supportive & Empathetic">Supportive & Empathetic</option>
                        </select>
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full py-4 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold text-lg transition-all shadow-lg hover:shadow-purple-500/25 disabled:opacity-50"
                    >
                        {loading ? 'Setting up memory...' : 'Continue to Connection'}
                    </button>
                </form>
            </div>
        </div>
    );
};

export default Onboarding;
