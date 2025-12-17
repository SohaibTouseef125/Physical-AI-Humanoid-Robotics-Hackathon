'use client';

import SignupForm from '@/components/auth/signup-form';
import ResponsiveLayout from '@/components/layout/responsive-layout';

const SignupPage = () => {
  return (
    <ResponsiveLayout>
      <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
        <SignupForm />
      </div>
    </ResponsiveLayout>
  );
};

export default SignupPage;