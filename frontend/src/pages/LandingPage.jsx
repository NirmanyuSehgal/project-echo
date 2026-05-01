import { Link } from 'react-router-dom';
import { Bot, Zap, Shield, Sparkles } from 'lucide-react';

const LandingPage = () => {
    return (
        <div className="min-h-screen flex flex-col items-center justify-center relative overflow-hidden bg-gradient-to-br from-neutral-900 via-neutral-900 to-black">
            {/* Decorative background gradients */}
            <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-purple-600/20 blur-[120px] rounded-full pointer-events-none" />
            <div className="absolute bottom-0 right-0 w-[500px] h-[500px] bg-blue-600/10 blur-[100px] rounded-full pointer-events-none" />

            <main className="z-10 flex flex-col items-center max-w-5xl mx-auto px-6 text-center mt-20">

                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-sm text-purple-300 mb-8 backdrop-blur-sm">
                    <Sparkles size={14} />
                    <span>Meet Your New Digital Companion</span>
                </div>

                <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6 bg-gradient-to-r from-white via-neutral-200 to-neutral-400 bg-clip-text text-transparent">
                    Project <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-500">Echo</span>
                </h1>

                <p className="text-xl md:text-2xl text-neutral-400 max-w-2xl mb-12 leading-relaxed">
                    A highly personalized AI assistant living right inside your Telegram. It learns about you, remembers your context, and adapts to your style.
                </p>

                <div className="flex flex-col sm:flex-row gap-4 mb-24 w-full sm:w-auto">
                    <Link
                        to="/signup"
                        className="px-8 py-4 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold transition-all shadow-[0_0_30px_-5px_rgba(168,85,247,0.4)] hover:shadow-[0_0_40px_-5px_rgba(168,85,247,0.6)] flex items-center justify-center gap-2"
                    >
                        Get Started Free
                    </Link>
                    <Link
                        to="/login"
                        className="px-8 py-4 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-white font-medium transition-all flex items-center justify-center backdrop-blur-sm"
                    >
                        Log In
                    </Link>
                </div>

                {/* Feature Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full text-left">
                    <div className="p-6 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-sm hover:bg-white/[0.07] transition-colors">
                        <div className="w-12 h-12 rounded-xl bg-purple-500/20 flex items-center justify-center mb-4 border border-purple-500/30">
                            <Bot className="text-purple-400" />
                        </div>
                        <h3 className="text-xl font-semibold mb-2">Deep Personalization</h3>
                        <p className="text-neutral-400">Echo learns your preferences through a seamless onboarding flow and remembers them forever.</p>
                    </div>

                    <div className="p-6 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-sm hover:bg-white/[0.07] transition-colors">
                        <div className="w-12 h-12 rounded-xl bg-blue-500/20 flex items-center justify-center mb-4 border border-blue-500/30">
                            <Zap className="text-blue-400" />
                        </div>
                        <h3 className="text-xl font-semibold mb-2">Lightning Fast</h3>
                        <p className="text-neutral-400">Powered by the Groq LPU engine, Echo responds to your messages with unprecedented speed.</p>
                    </div>

                    <div className="p-6 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-sm hover:bg-white/[0.07] transition-colors">
                        <div className="w-12 h-12 rounded-xl bg-emerald-500/20 flex items-center justify-center mb-4 border border-emerald-500/30">
                            <Shield className="text-emerald-400" />
                        </div>
                        <h3 className="text-xl font-semibold mb-2">Private & Secure</h3>
                        <p className="text-neutral-400">Your data and memories are secured and linked uniquely to your Telegram account.</p>
                    </div>
                </div>
            </main>

            <footer className="mt-auto py-8 text-neutral-500 text-sm">
                © 2026 Project Echo. All rights reserved.
            </footer>
        </div>
    );
};

export default LandingPage;
