import { useState } from 'react';
import { Bot, LogOut, ExternalLink, User as UserIcon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Profile = () => {
    const { user, loading, logout } = useAuth();

    const handleLogout = () => {
        logout();
    };

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-neutral-900">
                <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500"></div>
            </div>
        );
    }

    // The deep link URL that will trigger the bot's /start <token> command
    // In a real production app, you would use a secure, one-time or salted token here.
    // For this prototype, we pass the user's ID so the bot knows who just connected.
    const botDeepLink = `https://t.me/Echo_frienddd_bot?start=user_${user?.id}`;

    return (
        <div className="min-h-screen bg-neutral-900 px-4 py-12 flex flex-col relative overflow-hidden">
            <div className="absolute top-1/4 -right-1/4 w-[800px] h-[800px] bg-purple-600/5 blur-[120px] rounded-full pointer-events-none" />
            <div className="absolute bottom-1/4 -left-1/4 w-[800px] h-[800px] bg-blue-600/5 blur-[120px] rounded-full pointer-events-none" />

            <div className="max-w-4xl w-full mx-auto relative z-10 flex flex-col flex-1">
                {/* Header */}
                <div className="flex justify-between items-center mb-12">
                    <div className="text-2xl font-bold">
                        Project <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-500">Echo</span>
                    </div>
                    <button
                        onClick={handleLogout}
                        className="flex items-center gap-2 px-4 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-neutral-300 transition-colors"
                    >
                        <LogOut size={18} />
                        <span>Logout</span>
                    </button>
                </div>

                <div className="flex-1 flex items-center justify-center">
                    {/* Bot Connection Card */}
                    <div className="w-full max-w-2xl p-10 rounded-3xl bg-white/5 border border-white/10 backdrop-blur-md relative overflow-hidden shadow-2xl">
                        <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/10 blur-[60px] rounded-full pointer-events-none" />
                        
                        <div className="relative z-10 flex flex-col items-center text-center">
                            <div className="w-24 h-24 rounded-3xl bg-gradient-to-br from-purple-500 to-blue-500 flex items-center justify-center mb-8 shadow-xl shadow-purple-500/20">
                                <Bot className="text-white w-12 h-12" />
                            </div>

                            <h2 className="text-4xl font-bold mb-4">Your AI is Ready</h2>
                            
                            <p className="text-xl text-neutral-300 mb-10 max-w-lg">
                                We've customized Echo based on your profile. Connect to Telegram now to start chatting with your personalized companion.
                            </p>

                            <a
                                href={botDeepLink}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="group relative inline-flex items-center gap-3 px-10 py-5 rounded-2xl bg-white text-black font-bold text-xl transition-all hover:scale-105 hover:shadow-[0_0_40px_-10px_rgba(255,255,255,0.5)]"
                            >
                                <Bot size={28} />
                                <span>Open Telegram</span>
                                <ExternalLink size={24} className="opacity-50 group-hover:opacity-100 transition-opacity" />
                            </a>

                            {user?.telegram_id && (
                                <div className="mt-8 px-4 py-2 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center gap-2">
                                    <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                                    Successfully linked to Telegram
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Profile;
