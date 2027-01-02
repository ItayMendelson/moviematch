import { Navigate, Route, Routes } from 'react-router';
import { AboutPage } from './pages/AboutPage.tsx';
import { NotFoundPage } from './pages/NotFoundPage.tsx';
import { PlaceholderPage } from './pages/PlaceholderPage.tsx';
import { PrivacyNoticePage } from './pages/PrivacyNoticePage.tsx';
import { RegisterPage } from './pages/RegisterPage.tsx';
import { SignInPage } from './pages/SignInPage.tsx';
import { PLACEHOLDER_ROUTES } from './routes.ts';
import { RedirectIfSignedIn, RequireRegisteredUser } from './session/RouteGuards.tsx';

export function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/join" replace />} />
      <Route
        path="/sign-in"
        element={
          <RedirectIfSignedIn>
            <SignInPage />
          </RedirectIfSignedIn>
        }
      />
      <Route
        path="/register"
        element={
          <RedirectIfSignedIn>
            <RegisterPage />
          </RedirectIfSignedIn>
        }
      />
      <Route
        path="/privacy-notice"
        element={
          <RequireRegisteredUser notice="notice-screen">
            <PrivacyNoticePage />
          </RequireRegisteredUser>
        }
      />
      {PLACEHOLDER_ROUTES.map((route) => {
        const page = <PlaceholderPage title={route.title} chrome={route.chrome} />;
        return (
          <Route
            key={route.path}
            path={route.path}
            element={
              route.access === 'registered' ? (
                <RequireRegisteredUser notice="required">{page}</RequireRegisteredUser>
              ) : (
                page
              )
            }
          />
        );
      })}
      <Route path="/about" element={<AboutPage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
