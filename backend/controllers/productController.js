import Product from '../models/product.js';

//Create new product
export const createProduct = async (req, res) => {
    try{
        const product = await Product.create(req.body);
        res.json({
            message: 'Product created successfully',
            product
        });
    }catch(er){
        res.status(500).json({
            message: 'Server error',
            er
        });
    }
}

//Get all products
export const getProducts = async (req, res) => {
    try{
        const {search, category}=req.query;
        let filter={};
        if(search){
            filter.title={$regex: search, $options: 'i'};
        }
        if(category){
            filter.category=category;
        }
        const products = await Product.find().sort({createdAt: -1});
        res.json(products);
    }catch(er){
        res.status(500).json({
            message: 'Server error',
            er
        });
    }
}

//Update product
export const updateProduct = async (req, res) => {
    try{
        const updated = await Product.findByIdAndUpdate(
            req.params.id,
            req.body,
            {new: true}
        );
        res.json({
            message: 'Product updated successfully',
            updated
        });
    }catch(er){
        res.status(500).json({
            message: 'Server error',
            er
        });
    }
}

//Delete product
export const deleteProduct = async (req, res) => {
    try{
        await Product.findByIdAndDelete(req.params.id);
        res.json({
            message: 'Product deleted successfully'
        });
    }catch(er){
        res.status(500).json({
            message: 'Server error',
            er
        });
    }
}