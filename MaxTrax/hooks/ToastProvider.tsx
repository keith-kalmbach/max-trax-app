import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import {
  Animated,
  Easing,
  Platform,
  SafeAreaView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  ViewStyle,
} from "react-native";

type ToastType = "success" | "error";

type ToastOptions = {
  duration?: number; // ms
  actionLabel?: string;
  onAction?: () => void;
};

type InternalToast = {
  id: string;
  message: string;
  type: ToastType;
  options?: ToastOptions;
};

type ToastContextValue = {
  show: (message: string, type?: ToastType, options?: ToastOptions) => void;
  hide: () => void;
};

const ToastContext = createContext<ToastContextValue | null>(null);

const DEFAULT_DURATION = 2500;
const ENTER_DURATION = 280;
const EXIT_DURATION = 200;
const QUICK_EXIT_DURATION = 160;

// Muted colors (you can tweak to match branding)
const COLORS = {
  success: "#3C9A6A", // muted green
  error: "#D9534F", // muted red
  text: "#FFFFFF",
  actionText: "rgba(255,255,255,0.95)",
};

export const ToastProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [toast, setToast] = useState<InternalToast | null>(null);

  // Animated values
  const translateY = useRef(new Animated.Value(-48)).current; // start above screen
  const opacity = useRef(new Animated.Value(0)).current;

  // timer ref for auto-dismiss
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Helper: clear any existing auto-dismiss timer
  const clearTimer = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current as unknown as number);
      timeoutRef.current = null;
    }
  };

  // Animate toast in
  const animateIn = useCallback((duration = ENTER_DURATION) => {
    Animated.parallel([
      Animated.timing(translateY, {
        toValue: 0,
        duration,
        easing: Easing.out(Easing.cubic),
        useNativeDriver: true,
      }),
      Animated.timing(opacity, {
        toValue: 1,
        duration: duration,
        easing: Easing.out(Easing.cubic),
        useNativeDriver: true,
      }),
    ]).start();
  }, [opacity, translateY]);

  // Animate toast out and call callback when finished
  const animateOut = useCallback(
    (duration = EXIT_DURATION, onComplete?: () => void) => {
      clearTimer();
      Animated.parallel([
        Animated.timing(translateY, {
          toValue: -48,
          duration,
          easing: Easing.in(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(opacity, {
          toValue: 0,
          duration,
          easing: Easing.in(Easing.cubic),
          useNativeDriver: true,
        }),
      ]).start(() => {
        if (onComplete) onComplete();
      });
    },
    [opacity, translateY]
  );

  // Show a toast. If a toast is already visible, quickly animate it out then show new one.
  const show = useCallback(
  (message: string, type: ToastType = "success", options?: ToastOptions) => {
    const newToast: InternalToast = {
      id: String(Date.now()) + Math.random().toString(36).slice(2, 8),
      message,
      type,
      options,
    };

    // Make errors persist by default. Any toast with duration === 0 will not auto-dismiss.
    const duration = options?.duration ?? (type === "error" ? 0 : DEFAULT_DURATION);

    if (toast) {
      // Quick exit current, then set new and enter
      animateOut(QUICK_EXIT_DURATION, () => {
        setToast(newToast);

        requestAnimationFrame(() => {
          translateY.setValue(-48);
          opacity.setValue(0);
          animateIn();

          clearTimer();
          if (duration > 0) {
            timeoutRef.current = setTimeout(() => {
              animateOut();
              setTimeout(() => setToast(null), EXIT_DURATION + 20);
            }, duration);
          }
        });
      });
    } else {
      // No toast currently shown: set and animate in
      setToast(newToast);
      requestAnimationFrame(() => {
        translateY.setValue(-48);
        opacity.setValue(0);
        animateIn();

        clearTimer();
        if (duration > 0) {
          timeoutRef.current = setTimeout(() => {
            animateOut();
            setTimeout(() => setToast(null), EXIT_DURATION + 20);
          }, duration);
        }
      });
    }
  },
  [animateIn, animateOut, toast, translateY, opacity]
);

// ... existing code ...

  // Hide current toast immediately
  const hide = useCallback(() => {
    if (!toast) return;
    clearTimer();
    animateOut();
    setTimeout(() => setToast(null), EXIT_DURATION + 20);
  }, [animateOut, toast]);

  // Cleanup timers on unmount
  useEffect(() => {
    return () => {
      clearTimer();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <ToastContext.Provider value={{ show, hide }}>
      {children}
      {/* Root-level overlay: SafeAreaView so it sits below StatusBar on iOS */}
      <SafeAreaView pointerEvents="box-none" style={styles.overlayContainer}>
        {toast ? (
          <Animated.View
            accessibilityLiveRegion="polite"
            accessibilityRole="alert"
            pointerEvents="box-none"
            style={[
              styles.wrapper,
              {
                transform: [{ translateY }],
                opacity,
              },
            ]}
          >
            <View style={[styles.toast, { backgroundColor: COLORS[toast.type] }]}>
              <Text style={styles.messageText} numberOfLines={2}>
                {toast.message}
              </Text>

              {toast.options?.actionLabel && toast.options?.onAction ? (
                <TouchableOpacity
                  onPress={() => {
                    // run action, then hide
                    try {
                      toast.options?.onAction?.();
                    } catch (e) {
                      // swallow
                    }
                    hide();
                  }}
                  style={styles.actionButton}
                  accessibilityRole="button"
                >
                  <Text style={styles.actionText}>{toast.options.actionLabel}</Text>
                </TouchableOpacity>
              ) : null}

              <TouchableOpacity
                onPress={hide}
                style={styles.closeButton}
                accessibilityRole="button"
                accessibilityLabel="Dismiss"
              >
                <Text style={styles.closeText}>✕</Text>
              </TouchableOpacity>
            </View>
          </Animated.View>
        ) : null}
      </SafeAreaView>
    </ToastContext.Provider>
  );
};

// Hook to use the toast
export const useToast = (): ToastContextValue => {
  const ctx = useContext(ToastContext);
  if (!ctx) {
    throw new Error("useToast must be used within a ToastProvider");
  }
  return ctx;
};

const styles = StyleSheet.create({
  overlayContainer: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    // ensure overlay sits above most content
    zIndex: 9999,
    elevation: 9999,
    alignItems: "center",
    // allow touches to pass through except the toast itself
    pointerEvents: "box-none",
  } as ViewStyle,
  wrapper: {
    width: "100%",
    alignItems: "center",
    // small separation from top edge (SafeAreaView handles notch/indicator)
    paddingTop: Platform.OS === "android" ? 6 : 0,
    pointerEvents: "box-none",
  } as ViewStyle,
  toast: {
    minWidth: 260,
    maxWidth: 960,
    marginHorizontal: 12,
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 10,
    flexDirection: "row",
    alignItems: "center",
    shadowColor: "#000",
    shadowOpacity: 0.12,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 6 },
    elevation: 6,
  } as ViewStyle,
  messageText: {
    color: COLORS.text,
    flex: 1,
    fontSize: 14,
    lineHeight: 18,
    marginRight: 8,
  },
  actionButton: {
    paddingHorizontal: 8,
    paddingVertical: 6,
    marginRight: 6,
    justifyContent: "center",
    alignItems: "center",
  } as ViewStyle,
  actionText: {
    color: COLORS.actionText,
    fontWeight: "600",
    fontSize: 13,
  },
  closeButton: {
    paddingHorizontal: 6,
    paddingVertical: 6,
    justifyContent: "center",
    alignItems: "center",
  } as ViewStyle,
  closeText: {
    color: "rgba(255,255,255,0.95)",
    fontSize: 16,
    lineHeight: 16,
  },
});
/**
Usage:

// Wrap your app (usually in App.tsx or entry point)
import { ToastProvider } from './src/components/ToastProvider';

export default function App() {
  return (
    <ToastProvider>
      <YourRootNavigatorOrApp />
    </ToastProvider>
  );
}

// Use from any component:
import { useToast } from './src/components/ToastProvider';

function MyComponent() {
  const { show } = useToast();

  return (
    <Button
      title="Save"
      onPress={() =>
        show('Saved successfully', 'success', {
          duration: 3500,
          actionLabel: 'Undo',
          onAction: () => { /* undo logic */ /* },
        })
      }
    />
  );
}

Notes:
- The provider renders a single toast at a time and replaces the existing toast with a short exit animation.
- Auto-dismiss defaults to 3500ms. Pass duration: 0 to make it persist until explicitly hidden.
- Colors are defined at the top of the file; tweak to match your design system.
*/