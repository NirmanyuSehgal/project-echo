import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const Signup = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [verificationCode, setVerificationCode] = useState('');
    const [step, setStep] = useState('signup'); // 'signup' or 'verify'
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const { login, API_URL } = useAuth();
    const navigate = useNavigate();

    const handleSignup = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await axios.post(`${API_URL}/auth/signup`, {
                email,
                password
            });
            setStep('verify');
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to create account.');
        } finally {
            setLoading(false);
        }
    };

    const handleVerify = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await axios.post(`${API_URL}/auth/verify?email=${encodeURIComponent(email)}&code=${encodeURIComponent(verificationCode)}`);
            // Automatically log them in after verification
            await login(email, password);
            // navigation is handled by login
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to verify account.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-neutral-900 px-4 relative overflow-hidden">
            <div className="absolute top-1/4 -right-1/4 w-[500px] h-[500px] bg-purple-600/10 blur-[100px] rounded-full pointer-events-none" />
            <div className="absolute bottom-1/4 -left-1/4 w-[500px] h-[500px] bg-blue-600/10 blur-[100px] rounded-full pointer-events-none" />

            <div className="w-full max-w-md p-8 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-md shadow-2xl z-10">
                <div className="text-center mb-8">
                    <Link to="/" className="inline-block text-2xl font-bold mb-2">
                        Project <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-500">Echo</span>
                    </Link>
                    <h2 className="text-xl text-neutral-300 font-medium">
                        {step === 'signup' ? 'Create your account' : 'Verify your email'}
                    </h2>
                    {step === 'verify' && (
                        <p className="mt-2 text-sm text-neutral-400">
                            We sent a 6-digit code to {email}. Please enter it below.
                        </p>
                    )}
                </div>

                {error && (
                    <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm text-center">
                        {error}
                    </div>
                )}

                {step === 'signup' ? (
                    <form onSubmit={handleSignup} className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-neutral-400 mb-1">Email</label>
                            <input
                                type="email"
                                required
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 transition-all placeholder:text-neutral-600"
                                placeholder="you@example.com"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-neutral-400 mb-1">Password</label>
                            <input
                                type="password"
                                required
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                className="w-full px-4 py-3 rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 transition-all placeholder:text-neutral-600"
                                placeholder="••••••••"
                                minLength={6}
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={loading}
                            className="w-full py-3 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold transition-all mt-6 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {loading ? 'Creating account...' : 'Sign Up'}
                        </button>
                    </form>
                ) : (
                    <form onSubmit={handleVerify} className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-neutral-400 mb-1">Verification Code</label>
                            <input
                                type="text"
                                required
                                value={verificationCode}
                                onChange={(e) => setVerificationCode(e.target.value)}
                                className="w-full px-4 py-3 text-center tracking-widest text-xl rounded-xl bg-neutral-800/50 border border-neutral-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 transition-all placeholder:text-neutral-600"
                                placeholder="123456"
                                maxLength={6}
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={loading || verificationCode.length !== 6}
                            className="w-full py-3 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold transition-all mt-6 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {loading ? 'Verifying...' : 'Verify & Log In'}
                        </button>
                    </form>
                )}

                <p className="mt-6 text-center text-sm text-neutral-400">
                    Already have an account? <Link to="/login" className="text-purple-400 hover:text-purple-300 transition-colors">Log in</Link>
                </p>
            </div>
        </div>
    );
};

export default Signup;
