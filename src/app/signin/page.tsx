'use client';

import SigninForm from '@/components/auth/signin-form';
import ResponsiveLayout from '@/components/layout/responsive-layout';

const SigninPage = () => {
  return (
    <ResponsiveLayout>
      <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
        <SigninForm />
      </div>
    </ResponsiveLayout>
  );
};

export default SigninPage;