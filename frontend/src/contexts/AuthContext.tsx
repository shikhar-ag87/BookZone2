/**
 * Authentication context providing user state and auth operations.
 * Uses Supabase for authentication and backend API for user data.
 */
import {
    createContext,
    useContext,
    useEffect,
    useState,
    ReactNode,
} from "react";
import { User as SupabaseUser } from "@supabase/supabase-js";
import { supabase } from "../services/supabase";
import { api } from "../services/api";
import { User } from "../types";

interface AuthContextType {
    user: User | null;
    supabaseUser: SupabaseUser | null;
    loading: boolean;
    signIn: (email: string, password: string) => Promise<void>;
    signUp: (
        email: string,
        password: string,
        fullName: string
    ) => Promise<void>;
    signOut: () => Promise<void>;
    refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null);
    const [supabaseUser, setSupabaseUser] = useState<SupabaseUser | null>(null);
    const [loading, setLoading] = useState(true);

    const refreshUser = async () => {
        try {
            const userData = await api.get<User>("/auth/me");
            setUser(userData);
        } catch (error) {
            console.error("Failed to fetch user data:", error);
            setUser(null);
        }
    };

    useEffect(() => {
        // Check active session on mount
        supabase.auth.getSession().then(({ data: { session } }) => {
            if (session) {
                setSupabaseUser(session.user);
                localStorage.setItem("access_token", session.access_token);
                refreshUser().finally(() => setLoading(false));
            } else {
                setLoading(false);
            }
        });

        // Listen for auth state changes
        const {
            data: { subscription },
        } = supabase.auth.onAuthStateChange((_event, session) => {
            setSupabaseUser(session?.user ?? null);
            if (session) {
                localStorage.setItem("access_token", session.access_token);
                refreshUser();
            } else {
                localStorage.removeItem("access_token");
                setUser(null);
            }
        });

        return () => subscription.unsubscribe();
    }, []);

    const signIn = async (email: string, password: string) => {
        const { data, error } = await supabase.auth.signInWithPassword({
            email,
            password,
        });

        if (error) throw error;

        if (data.session) {
            localStorage.setItem("access_token", data.session.access_token);
            await refreshUser();
        }
    };

    const signUp = async (
        email: string,
        password: string,
        fullName: string
    ) => {
        // Register via backend API
        await api.post(
            "/auth/register",
            {
                email,
                password,
                full_name: fullName,
            },
            false
        );

        // Sign in after successful registration
        await signIn(email, password);
    };

    const signOut = async () => {
        await supabase.auth.signOut();
        localStorage.removeItem("access_token");
        setUser(null);
        setSupabaseUser(null);
    };

    return (
        <AuthContext.Provider
            value={{
                user,
                supabaseUser,
                loading,
                signIn,
                signUp,
                signOut,
                refreshUser,
            }}
        >
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
}
