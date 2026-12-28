import { initializeApp, getApps } from "firebase/app";
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
  updateProfile,
} from "firebase/auth";

const firebaseConfig = {
  apiKey: process.env.REACT_APP_FIREBASE_API_KEY,
  authDomain: process.env.REACT_APP_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.REACT_APP_FIREBASE_PROJECT_ID,
  appId: process.env.REACT_APP_FIREBASE_APP_ID,
};

export const isFirebaseConfigured = Boolean(
  firebaseConfig.apiKey && firebaseConfig.projectId
);

let authInstance = null;
if (isFirebaseConfigured) {
  const app = getApps().length ? getApps()[0] : initializeApp(firebaseConfig);
  authInstance = getAuth(app);
}

export async function firebaseRegister(email, password, fullName) {
  if (!authInstance) return null;
  const cred = await createUserWithEmailAndPassword(authInstance, email, password);
  if (fullName) {
    await updateProfile(cred.user, { displayName: fullName });
  }
  return cred.user.getIdToken();
}

export async function firebaseLogin(email, password) {
  if (!authInstance) return null;
  const cred = await signInWithEmailAndPassword(authInstance, email, password);
  return cred.user.getIdToken();
}

export async function firebaseLogout() {
  if (authInstance) {
    await signOut(authInstance);
  }
}
