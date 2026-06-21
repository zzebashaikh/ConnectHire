import mongoose from 'mongoose';
const applicationSchema=new mongoose.Schema({candidateId:{type:mongoose.Schema.Types.ObjectId,ref:'User',required:true,index:true},jobId:{type:mongoose.Schema.Types.ObjectId,ref:'Job',required:true,index:true},status:{type:String,enum:['Applied','Shortlisted','Rejected','Hired'],default:'Applied'},coverNote:String,appliedDate:{type:Date,default:Date.now}},{timestamps:true});
applicationSchema.index({candidateId:1,jobId:1},{unique:true});
export default mongoose.model('Application',applicationSchema);
