import mongoose from 'mongoose';
export async function connectDB(){
  try { await mongoose.connect(process.env.MONGO_URI || 'mongodb://127.0.0.1:27017/connecthire'); console.log('MongoDB connected'); }
  catch(error){ console.warn(`MongoDB unavailable: ${error.message}. API is running; connect MongoDB to use persistence.`); }
}
