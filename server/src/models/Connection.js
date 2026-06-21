import mongoose from 'mongoose';
const connectionSchema=new mongoose.Schema({sender:{type:mongoose.Schema.Types.ObjectId,ref:'User',required:true,index:true},receiver:{type:mongoose.Schema.Types.ObjectId,ref:'User',required:true,index:true},status:{type:String,enum:['Pending','Accepted'],default:'Pending'}},{timestamps:true});
connectionSchema.index({sender:1,receiver:1},{unique:true});
export default mongoose.model('Connection',connectionSchema);
