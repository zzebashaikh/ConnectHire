import mongoose from 'mongoose';
const itemSchema=new mongoose.Schema({title:String,institution:String,startDate:Date,endDate:Date,description:String},{_id:false});
const userSchema=new mongoose.Schema({name:{type:String,required:true,trim:true},email:{type:String,required:true,unique:true,lowercase:true,index:true},password:{type:String,required:true,select:false},role:{type:String,enum:['candidate','recruiter','admin'],default:'candidate'},profilePhoto:String,headline:String,location:String,skills:[String],education:[itemSchema],experience:[itemSchema],bio:String,company:{name:String,website:String,industry:String},preferences:{locations:[String],jobTypes:[String],minimumSalary:Number},connections:[{type:mongoose.Schema.Types.ObjectId,ref:'User'}]},{timestamps:true});
userSchema.methods.toJSON=function(){const obj=this.toObject();delete obj.password;return obj};
export default mongoose.model('User',userSchema);
